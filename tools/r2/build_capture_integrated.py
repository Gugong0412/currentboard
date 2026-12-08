"""Build and independently flatten a graphical, hierarchical EDIF design.

Input: checked individual EDIFs in R2_CAPTURE_ALL_001. Output: one import file.
No source circuitry changes. Actual Capture import still requires target testing.
"""
import collections
import copy
import csv
import hashlib
import json
import re
import shutil
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from export_capture_all import (ROOT,SOURCE,OUT as OLD,children,one,identifier,readable,
    safe,name,quoted,pt,disp,path,annotation,property_,write_json,csvfile,checksum)
from render_capture_reference import Renderer

OUT=ROOT/'R2_CAPTURE_INTEGRATED_002'


class Quoted(str): pass


def read(s):
    stack=[]; roots=[]
    for t in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',s):
        if t=='(':
            a=[]; (stack[-1] if stack else roots).append(a);stack.append(a)
        elif t==')': stack.pop()
        else: stack[-1].append(Quoted(json.loads(t)) if t.startswith('"') else t)
    assert not stack and len(roots)==1
    return roots[0]


def dump(x):
    if isinstance(x,list):
        pieces=[dump(y) for y in x]
        return '('+(' ' if sum(map(len,pieces))<180 else '\n').join(pieces)+')'
    if isinstance(x,Quoted): return json.dumps(str(x),ensure_ascii=True)
    return str(x)


def props_edif(x):
    return {readable(p[1]):one(p,'string')[1] for p in children(x,'property')}


def build():
    OUT.mkdir(exist_ok=True)
    with (OLD/'checks/ALL_PIN_NETS.csv').open(encoding='utf-8-sig',newline='') as f: pinrows=list(csv.DictReader(f))
    bysheet=collections.defaultdict(dict); net_sheets=collections.defaultdict(set)
    for row in pinrows:
        if row['CaptureNet']=='NC':continue
        bysheet[row['Sheet']][row['CaptureNet']]=row['KiCadNet']
        net_sheets[row['KiCadNet']].add(row['Sheet'])
    shared={n:ss for n,ss in net_sheets.items() if len(ss)>1}
    assert all(not n.startswith('/') for n in shared), 'Local nets must not escape their sheet'
    cells=[]; branches=[]; tech=None; portmap=[]; branchmeta=[]
    rootitems=[]; rootnets=collections.defaultdict(list); rootfigs=collections.defaultdict(list); rootdisplays=collections.defaultdict(list)
    order=sorted(bysheet,key=lambda s:[int(t) if t.isdigit() else t for t in re.split(r'(\d+)',s)])
    for idx,sheet in enumerate(order):
        tree=read((OLD/'edif'/f'{sheet}.edf').read_text(encoding='ascii')); lib=one(tree,'library')
        tech=tech or copy.deepcopy(one(lib,'technology'))
        leaf=next(c for c in children(lib,'cell') if identifier(c[1])==safe(sheet))
        for c in children(lib,'cell'):
            if c is not leaf: cells.append(c)
        view=one(leaf,'view'); iface=one(view,'interface'); page=one(one(view,'contents'),'page')
        nets={readable(n[1]):n for n in children(page,'net')}
        ports=sorted(n for n in bysheet[sheet].values() if n in shared)
        assert ports
        body=['symbol']; rows=(len(ports)+1)//2; width=4800; height=max(1000,rows*150+450)
        body.append(read(f'(figure GRAPHIC (rectangle (pt 0 0) (pt {width} {-height})))'))
        body.append(read(annotation(sheet,(width//2,-140),'TEXT','CENTERCENTER')))
        pos=(800+(idx%5)*9000,-1300-(idx//5)*4400)
        localports={}
        for i,net in enumerate(ports):
            left=i<rows; r=i if left else i-rows; y=-400-r*150
            loc=(-200,y) if left else (width+200,y)
            end=(0,y) if left else (width,y)
            pid='H_'+safe(net); localports[net]=pid
            iface.append(read(f'(port (rename {pid} {quoted(net)}) (direction INOUT))'))
            body.append(read(f'(portImplementation {pid} (connectLocation (figure GRAPHIC (dot {pt(loc)}))) {path([loc,end])})'))
            rootdisplays[net].append(read(disp((pos[0]+(80 if left else width-80),pos[1]+y),'SMALL','CENTERLEFT' if left else 'CENTERRIGHT')))
            short=net; n=nets[short]
            one(n,'joined').append(['portRef',pid])
            # Attach the hierarchical port at an existing named wire endpoint.
            sd=n[1][2]; d=one(sd,'display') if len(children(sd,'display'))==1 else children(sd,'display')[0]
            origin=one(one(d,'origin'),'pt'); anchor=(int(origin[1]),int(origin[2])-35)
            page.append(read(f'(portImplementation {pid} (connectLocation (figure GRAPHIC (dot {pt(anchor)}))) '+path([anchor,(anchor[0]-65,anchor[1]+35),(anchor[0]-65,anchor[1]-35),anchor])+')'))
            abs_loc=(pos[0]+loc[0],pos[1]+loc[1]); stub=(abs_loc[0]+(-200 if left else 200),abs_loc[1])
            rootnets[net].append(['portRef',pid,['instanceRef','BLOCK_'+sheet]])
            rootfigs[net].append(read(path([abs_loc,stub],'WIRE')))
            portmap.append(dict(Sheet=sheet,PortID=pid,Net=net,RootInstance='BLOCK_'+sheet))
        iface.append(body)
        # Keep every net's original scoped name as provenance, not as an electrical substitute.
        for short,n in nets.items(): n.append(read(property_('SourceNativeNet',bysheet[sheet][short])))
        branches.append(leaf)
        rootitems.append(read(f'(instance BLOCK_{sheet} (viewRef SCHEMATIC (cellRef {safe(sheet)})) (transform (origin {pt(pos)})))'))
        branchmeta.append(dict(Sheet=sheet,Ports=len(ports),OriginalParts=sum(1 for r in children(page,'instance'))))
    for net in sorted(rootnets):
        figs=rootfigs[net]
        rootitems.append(['net',['rename',safe(net),['stringDisplay',Quoted(net),*rootdisplays[net]]],['joined',*rootnets[net]],*figs,read(property_('SourceNativeNet',net))])
    rootitems.insert(0,read('(commentGraphics '+annotation('R2-008 / 35 hierarchical sheets / one-file import / 379 parts',(800,-450),'TEXT')+' '+annotation('Matching root port names are joined by explicit EDIF nets. Original local nets stay inside each leaf.',(800,-700),'TEXT')+')'))
    root=['cell','R2_INTEGRATED',['cellType','GENERIC'],['view','SCHEMATIC',['viewType','SCHEMATIC'],['interface'],['contents',['page','ROOT',read('(pageSize (rectangle (pt 0 -33110) (pt 46772 0)))'),*rootitems]]]]
    names=[identifier(c[1]) for c in cells+branches+[root]]
    assert len(names)==len(set(names))
    full=['edif','R2_INTEGRATED_002',['edifVersion','2','0','0'],['edifLevel','0'],['keywordMap',['keywordLevel','0']],['library','DDI_INTEGRATED',['edifLevel','0'],tech,*cells,*branches,root],['design','R2_INTEGRATED_002',['cellRef','R2_INTEGRATED',['libraryRef','DDI_INTEGRATED']]]]
    target=OUT/'R2_ALL_IN_ONE.edf'
    target.write_text(dump(full)+'\n',encoding='ascii')
    csvfile(OUT/'checks/HIERARCHICAL_PORTS.csv',portmap)
    write_json(OUT/'checks/HIERARCHY.json',branchmeta)
    return target,order


def flatten(tree,native):
    """Resolve actual nested portRef connectivity, independently of SourceNativeNet metadata."""
    lib=one(tree,'library'); cells={identifier(c[1]):c for c in children(lib,'cell')}
    root=one(one(tree,'design'),'cellRef')[1]
    parent={}; terminal={}; netlabels=collections.defaultdict(set); sheets=set(); partprops={}
    def find(a):
        parent.setdefault(a,a)
        if parent[a]!=a:parent[a]=find(parent[a])
        return parent[a]
    def union(a,b):parent[find(a)]=find(b)
    def visit(cid,scope):
        view=one(cells[cid],'view'); iface=one(view,'interface')
        ports={identifier(p[1]):p for p in children(iface,'port')}
        for pid in ports:find(('port',scope,pid))
        content=one(view,'contents'); sheets.add(cid)
        for page in children(content,'page'):
            insts={identifier(i[1]):i for i in children(page,'instance')}
            for iid,inst in insts.items():
                child=one(one(inst,'viewRef'),'cellRef')[1]; cv=one(cells[child],'view'); ci=one(cv,'interface'); cscope=scope+(iid,)
                if children(cv,'contents'):visit(child,cscope)
                else:
                    ref=one(inst,'designator')[1]; assert ref not in partprops
                    partprops[ref]=props_edif(inst)
                    for p in children(ci,'port'):
                        pid=identifier(p[1]); pin=one(p,'designator')[1]
                        terminal[(ref,pin)]=('port',cscope,pid);find(terminal[(ref,pin)])
            for net in children(page,'net'):
                nid=('net',scope,identifier(net[1]));find(nid)
                for p in one(net,'joined')[1:]:
                    pid=identifier(p[1]); ir=children(p,'instanceRef')
                    if ir:
                        iid=ir[0][1]; assert iid in insts
                        ci=one(one(cells[one(one(insts[iid],'viewRef'),'cellRef')[1]],'view'),'interface')
                        assert pid in {identifier(p[1]) for p in children(ci,'port')}
                        dest=('port',scope+(iid,),pid)
                    else:
                        assert pid in ports
                        dest=('port',scope,pid)
                    union(nid,dest)
                netlabels[nid].add(props_edif(net)['SourceNativeNet'])
    visit(root,())
    assert set(terminal)==set(native)
    expected=collections.defaultdict(set); actual=collections.defaultdict(set)
    for key,n in native.items():expected[n].add(key)
    for key,node in terminal.items():actual[find(node)].add(key)
    assert {frozenset(s) for s in actual.values()}=={frozenset(s) for s in expected.values()}, 'hierarchy connectivity mismatch'
    derivedlabels=collections.defaultdict(set)
    for nid,labels in netlabels.items():derivedlabels[find(nid)]|=labels
    flat=[]
    for key,node in terminal.items():
        original=native[key]; labels=derivedlabels[find(node)]
        if original.startswith('unconnected-'):assert not labels
        else:assert labels=={original},(key,labels,original)
        flat.append(dict(Reference=key[0],Pin=key[1],ResolvedNet=next(iter(labels)) if labels else original))
    return flat,partprops,len(sheets)


def main():
    before={p.relative_to(SOURCE).as_posix():checksum(p) for p in SOURCE.rglob('*') if p.is_file()}
    target,order=build(); tree=read(target.read_text(encoding='ascii'))
    native_xml=ET.parse(OLD/'evidence/native/verified_netlist.xml').getroot()
    native={(n.get('ref'),n.get('pin')):net.get('name') for net in native_xml.findall('./nets/net') for n in net.findall('node')}
    flat,parts,sheets=flatten(tree,native)
    with (OLD/'checks/ALL_PART_PROPERTIES_UTF8.csv').open(encoding='utf-8-sig',newline='') as f: originals={r['Reference']:r for r in csv.DictReader(f)}
    assert set(parts)==set(originals)
    for ref,p in parts.items():
        for k in ('Value','Population'):assert p[k]==originals[ref][k]
    # A disconnected hierarchy port and an accidental ground short must be detected.
    for mutation in ('open','short'):
        bad=copy.deepcopy(tree); cells=children(one(bad,'library'),'cell'); root=next(c for c in cells if c[1]=='R2_INTEGRATED'); page=one(one(one(root,'view'),'contents'),'page'); nets=children(page,'net')
        ground=next(n for n in nets if readable(n[1])=='GND')
        if mutation=='open': one(ground,'joined').pop()
        else:
            other=next(n for n in nets if readable(n[1])!='GND');one(ground,'joined').append(copy.deepcopy(one(other,'joined')[1]))
        try:flatten(bad,native)
        except AssertionError:pass
        else:raise AssertionError('Mutation not detected: '+mutation)
    csvfile(OUT/'checks/FLATTENED_PIN_NETS.csv',flat)
    assert before=={p.relative_to(SOURCE).as_posix():checksum(p) for p in SOURCE.rglob('*') if p.is_file()}
    summary=dict(status='PASS_LOCAL_HIERARCHY_CAPTURE_IMPORT_NOT_TESTED',physical_parts=len(parts),pins=len(native),hierarchical_pages=sheets,leaf_pages=len(order),native_named_nets=len({n for n in native.values() if not n.startswith('unconnected-')}),nc_pins=sum(n.startswith('unconnected-') for n in native.values()),hierarchy_port_count=sum(json.loads((OUT/'checks/HIERARCHY.json').read_text())[i]['Ports'] for i in range(len(order))),edif_sha256=checksum(target),source_files_unchanged=len(before),negative_tests=['detect disconnected root-to-leaf port','detect accidental short between distinct root nets'],limitations=['Capture 17.2 actual import, hierarchical port rendering, resulting DSN netlist and DRC not tested','Requires licensed full Design Entry CIS / Capture; not Lite','CIS/PCB footprint mapping not performed'])
    write_json(OUT/'checks/VALIDATION.json',summary)
    # Reference SVGs are generated from the actual integrated file, including hierarchical ports.
    for folder in ('reference/converted','reference/qa','reference/kicad'): (OUT/folder).mkdir(parents=True,exist_ok=True)
    for f in (OLD/'reference/kicad').glob('*.svg'):shutil.copy2(f,OUT/'reference/kicad'/f.name)
    for sheet in order:
        im=Renderer(target,cell=safe(sheet)).render(OUT/'reference/converted'/f'{sheet}.svg')
        if sheet=='B5_VCI':im.save(OUT/'reference/qa/B5_VCI.png')
        shutil.copy2(OLD/'checks'/f'{sheet}_pins.csv',OUT/'checks'/f'{sheet}_pins.csv')
    im=Renderer(target).render(OUT/'reference/converted/DDI_Phase2_2_R2.svg'); im.save(OUT/'reference/qa/INTEGRATED_ROOT.png')
    shutil.copy2(OLD/'checks/DDI_Phase2_2_R2_pins.csv',OUT/'checks/DDI_Phase2_2_R2_pins.csv')
    html=(OLD/'COMPARE.html').read_text(encoding='utf-8')
    html=html.replace('35개 회로 + 최상위 구성도 · 개별 EDIF로 가져오기','35개 회로 + 연결된 계층 구성도 · 통합 EDIF 한 번 가져오기').replace("'edif/'+p.name+'.edf'","'R2_ALL_IN_ONE.edf'").replace('전체 페이지 비교','통합 변환 비교')
    (OUT/'COMPARE.html').write_text(html,encoding='utf-8')
    for f in ('ALL_PART_PROPERTIES_UTF8.csv','ALL_PIN_NETS.csv','CROSS_SHEET_NETS.csv','SOURCE_SHA256.json'):shutil.copy2(OLD/'checks'/f,OUT/'checks'/f)
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
