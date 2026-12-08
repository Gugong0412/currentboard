"""R2-008 -> independent, graphical EDIF pages for Capture 17.2 import trials.

No changes to KiCad sources. Not a native DSN writer. Run the native verification
adapter into R2_CAPTURE_ALL_001/evidence/native before running this script.
"""
from pathlib import Path
import collections
import csv
import hashlib
import html
import json
import math
import re
import shutil
import xml.etree.ElementTree as ET

from export_b5_vci_edif import parse, children, one, props, u, xy, pt, disp, path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'R2_REPAIRED_008'
OUT = ROOT / 'R2_CAPTURE_ALL_001'


def quoted(s):
    # EDIF decimal character escape; all source metadata is also retained in CSV.
    return '"' + ''.join(c if 32 <= ord(c) <= 126 and c not in '%"' else f'%{ord(c)}%' for c in s) + '"'


def safe(s):
    return 'X_' + re.sub(r'[^A-Za-z0-9_]', '_', s)


def name(s):
    return f'(rename {safe(s)} {quoted(s)})'


def annotation(s, p, style='SMALL', justify='CENTERLEFT'):
    return f'(annotate (stringDisplay {quoted(s)} {disp(p,style,justify)}))'


def property_(key, value):
    return f'(property {name(key)} (string {quoted(value)}))'


def checksum(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write_json(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n',encoding='utf-8')


def csvfile(p, rows, headers=None):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,headers or list(rows[0])); w.writeheader(); w.writerows(rows)


def rotate(p, angle):
    c=round(math.cos(math.radians(angle))); s=round(math.sin(math.radians(angle)))
    return (p[0]*c-p[1]*s, p[0]*s+p[1]*c)


def source_graph(a):
    """Resolve actual drawing segments including T junctions, not only endpoints."""
    parent={}
    def find(p):
        parent.setdefault(p,p)
        if parent[p]!=p: parent[p]=find(parent[p])
        return parent[p]
    def union(p,q): parent[find(p)]=find(q)
    segs=[[xy(p) for p in one(w,'pts')[1:]] for w in children(a,'wire')]
    labels=children(a,'label')+children(a,'global_label')
    points={p for seg in segs for p in seg} | {xy(one(l,'at')) for l in labels}
    points|={xy(one(j,'at')) for j in children(a,'junction')}
    for p,q in segs:
        for r in points:
            cross=(r[0]-p[0])*(q[1]-p[1])-(r[1]-p[1])*(q[0]-p[0])
            if cross==0 and min(p[0],q[0])<=r[0]<=max(p[0],q[0]) and min(p[1],q[1])<=r[1]<=max(p[1],q[1]):
                union(p,r)
    named={}
    for l in labels:
        root=find(xy(one(l,'at')))
        assert root not in named or named[root]==l[1], (root,named.get(root),l[1])
        named[root]=l[1]
    return segs, labels, find, named


def primitive(g):
    typ=g[0]
    if typ=='rectangle':
        return f'(figure GRAPHIC (rectangle {pt(xy(one(g,"start")))} {pt(xy(one(g,"end")))}))'
    if typ=='polyline': return path([xy(p) for p in one(g,'pts')[1:]])
    if typ=='circle':
        x,y=xy(one(g,'center')); r=u(one(g,'radius')[1])
        return f'(figure GRAPHIC (circle {pt((x-r,y))} {pt((x+r,y))}))'
    if typ=='arc':
        points=[xy(one(g,k)) for k in ('start','mid','end')]
        return f'(figure GRAPHIC (openShape (curve (arc {" ".join(pt(p) for p in points)}))))'
    raise ValueError('Unsupported graphic '+typ)


def zigzag(rect):
    x1,y1=xy(one(rect,'start')); x2,y2=xy(one(rect,'end'))
    if abs(y2-y1)>abs(x2-x1):
        cx=round((x1+x2)/2); lo,hi=sorted((y1,y2)); amp=max(40,abs(x2-x1)//2)
        ps=[(cx,lo)]+[(cx+amp*(1 if i%2 else -1),round(lo+(hi-lo)*(2*i-1)/12)) for i in range(1,7)]+[(cx,hi)]
    else:
        cy=round((y1+y2)/2); lo,hi=sorted((x1,x2)); amp=max(40,abs(y2-y1)//2)
        ps=[(lo,cy)]+[(round(lo+(hi-lo)*(2*i-1)/12),cy+amp*(1 if i%2 else -1)) for i in range(1,7)]+[(hi,cy)]
    return path(ps)


def compile_page(file, native, native_components):
    a=parse(file.read_text(encoding='utf-8')); title=file.stem
    paper=one(a,'paper')[1]
    width,height={'A3':(16535,11693),'A2':(23386,16535)}[paper]
    libs={x[1]:x for x in children(one(a,'lib_symbols'),'symbol')}
    symbols=children(a,'symbol'); instances={props(s)['Reference']:s for s in symbols}
    segs,labels,find,named=source_graph(a)
    actual={k:v for k,v in native.items() if k[0] in instances}
    nets=collections.defaultdict(list)
    for k,v in actual.items():
        if not v.startswith('unconnected-'): nets[v].append(k)
    netnames={n:n.rsplit('/',1)[-1] for n in nets}
    assert len(netnames)==len(set(netnames.values()))
    items=[]; cells=[]; rows=[]; partrows=[]; nc=[]; flags=[]; resistorrefs=[]; pincoords={}; source_ports={}
    for ref,inst in instances.items():
        pr=props(inst); lid=one(inst,'lib_id')[1]; lib=libs[lid]
        at=one(inst,'at'); ix,iy=xy(at); angle=int(at[3])
        assert angle in (0,90,180,270) and not children(inst,'mirror')
        def absolute(p):
            x,y=rotate(p,angle); return (ix+x,-iy+y)
        def draw_loc(p):
            x,y=absolute(p); return (x,-y)
        symbol=[]; ports=[]; pinlist=[]
        resistor=lid=='DDI_Project:R' or 'SHUNT_' in lid
        if resistor: resistorrefs.append(ref)
        for sub in children(lib,'symbol'):
            unit=int(sub[1].rsplit('_',2)[-2])
            if unit not in (0,int(one(inst,'unit')[1])): continue
            for g in sub[2:]:
                if not isinstance(g,list): continue
                if g[0]!='pin':
                    symbol.append(zigzag(g) if resistor and g[0]=='rectangle' else primitive(g))
                    continue
                num=one(g,'number')[1]; pname=one(g,'name')[1]; typ=g[1]
                loc=xy(one(g,'at')); theta=float(one(g,'at')[3]); length=u(one(g,'length')[1])
                end=(loc[0]+round(math.cos(math.radians(theta))*length),loc[1]+round(math.sin(math.radians(theta))*length))
                direction={'input':'INPUT','power_in':'INPUT','output':'OUTPUT','power_out':'OUTPUT','open_collector':'OUTPUT','open_emitter':'OUTPUT'}.get(typ,'INOUT')
                ports.append(f'(port {name(num)} (direction {direction}) (designator {quoted(num)}) {property_("PinName",pname)} {property_("KiCadPinType",typ)})')
                symbol.append(f'(portImplementation {safe(num)} (connectLocation (figure GRAPHIC (dot {pt(loc)}))) {path([loc,end])})')
                pinlist.append((num,pname,loc,end,typ))
        # Explicit pin labels: no pin names are inferred from reference prefixes.
        for num,pname,loc,end,typ in pinlist:
            if len(pinlist)>2 and not resistor:
                symbol.append(annotation(num,((loc[0]+end[0])//2,(loc[1]+end[1])//2+30),'PIN'))
                dx,dy=end[0]-loc[0],end[1]-loc[1]
                if dx:
                    symbol.append(annotation(pname,(end[0]+(35 if dx>0 else -35),end[1]),'PIN','CENTERLEFT' if dx>0 else 'CENTERRIGHT'))
                else:
                    symbol.append(annotation(pname,(end[0]+35,end[1]+(35 if dy>0 else -35)),'PIN'))
            elif resistor and len(pinlist)==4:
                symbol.append(annotation(num,(loc[0]+30,loc[1]+35),'PIN'))
            if ref.startswith('#'):
                assert draw_loc(loc) in {p for seg in segs for p in seg}
                flags.append(dict(Sheet=title,Reference=ref,Net=named[find(draw_loc(loc))],Treatment='graphical ERC marker; not a Capture component'))
                continue
            key=(ref,num); expected=native[key]; pincoords[key]=absolute(loc)
            source_ports[key]=(pname,typ)
            if expected.startswith('unconnected-'):
                assert find(draw_loc(loc)) not in named, (title,key,'NC connected to a label')
                nc.append(key)
            else:
                assert named[find(draw_loc(loc))]==netnames[expected],(title,key,expected)
            rows.append(dict(Sheet=title,Reference=ref,Pin=num,PinName=pname,KiCadNet=expected,CaptureNet='NC' if key in nc else netnames[expected],Population=pr.get('Population',''),PinType=typ))
        if ref.startswith('#'):
            # Preserve the original marker visually, without inventing a PCB part.
            # The translated transform belongs to a graphical instance in commentGraphics.
            cells.append(f'(cell {safe(ref)} (cellType GENERIC) (view NORMAL (viewType SCHEMATIC) (interface (symbol {" ".join(symbol)}))))')
            items.append(f'(commentGraphics (instance {safe(ref)} (viewRef NORMAL (cellRef {safe(ref)})) (transform (orientation R{angle}) (origin (pt {ix} {-iy})))))')
            items.append('(commentGraphics '+annotation('PWR_FLAG (KiCad ERC)',(ix+150,-iy),'SMALL')+')')
            continue
        assert ref in native_components
        assert pr['Value']==native_components[ref]['value']
        assert set(num for num,*_ in pinlist)=={p for r,p in actual if r==ref}
        # Per-instance symbols let default Value resolve before instance overrides are read.
        # designator maps to Capture Part Reference; instance would display internal INS names.
        for prop in children(inst,'property'):
            if prop[1] not in ('Reference','Value'): continue
            px,py=xy(one(prop,'at')); local=rotate((px-ix,iy-py),-angle)
            justify='CENTERLEFT' if children(one(prop,'effects'),'justify') else 'CENTERCENTER'
            display=disp(local,'TEXT',justify)
            symbol.append(f'(keywordDisplay designator {display})' if prop[1]=='Reference' else f'(propertyDisplay {safe("Value")} {display})')
        defaults=[property_('Value',pr['Value']),f'(designator {quoted(ref)})']
        cells.append(f'(cell {safe(ref)} (cellType GENERIC) (view NORMAL (viewType SCHEMATIC) (interface {" ".join(defaults+ports)} (symbol {" ".join(symbol)}))))')
        ip=[property_('Value',pr['Value']),property_('Population',pr.get('Population','')),property_('DNP',one(inst,'dnp')[1]),property_('SourceReference',ref)]
        for key in ('MPN','Footprint','Manufacturer','Note','DesignStatus'):
            val=pr.get(key,'')
            if val.isascii(): ip.append(property_('SourceFootprint' if key=='Footprint' else key,val))
        if resistor: ip.append(property_('SymbolStyle','ANSI_ZIGZAG'))
        items.append(f'(instance {safe(ref)} (viewRef NORMAL (cellRef {safe(ref)})) (transform (orientation R{angle}) (origin (pt {ix} {-iy}))) (designator {quoted(ref)}) {" ".join(ip)})')
        partrows.append({'Sheet':title,'Reference':ref,**{k:pr.get(k,'') for k in ('Value','Population','MPN','Manufacturer','Footprint','Rating','Note')}})
    # Nets carry both electrical joined endpoints and original routed wire figures.
    net_wire_count=0
    for n,nodes in sorted(nets.items()):
        short=netnames[n]
        displays=' '.join(disp((xy(one(l,'at'))[0],-xy(one(l,'at'))[1]+35),'NETTEXT') for l in labels if l[1]==short)
        joined=' '.join(f'(portRef {safe(pin)} (instanceRef {safe(ref)}))' for ref,pin in nodes)
        wires=[]
        for seg in segs:
            if named.get(find(seg[0]))==short:
                wires.append(path([(x,-y) for x,y in seg],'WIRE')); net_wire_count+=1
        for j in children(a,'junction'):
            x,y=xy(one(j,'at'))
            if named.get(find((x,y)))==short: wires.append(f'(figure WIRE (dot (pt {x} {-y})))')
        items.append(f'(net (rename {safe(short)} (stringDisplay {quoted(short)} {displays})) (joined {joined}) {" ".join(wires)})')
    assert net_wire_count==len(segs),(title,'unassigned wire',net_wire_count,len(segs))
    for ref,num in nc:
        x,y=pincoords[(ref,num)]
        items.append(f'(commentGraphics {path([(x-30,y-30),(x+30,y+30)])} {path([(x-30,y+30),(x+30,y-30)])} {annotation("NC",(x+45,y+40),"PIN")})')
    for t in children(a,'text'):
        x,y=xy(one(t,'at'))
        items.append('(commentGraphics '+annotation(t[1],(x,-y))+')')
    for g in children(a,'polyline'):
        points=[xy(p) for p in one(g,'pts')[1:]]
        items.append('(commentGraphics '+path([(x,-y) for x,y in points])+')')
    # Root is a graphical page index only, not a fabricated electrical hierarchy.
    for sh in children(a,'sheet'):
        x,y=xy(one(sh,'at')); w,h=xy(one(sh,'size')); pr=props(sh)
        items.append(f'(commentGraphics (figure GRAPHIC (rectangle (pt {x} {-y}) (pt {x+w} {-y-h}))) {annotation(pr["Sheetname"],(x+70,-y-90),"TEXT")} {annotation(pr["Sheetfile"],(x+70,-y-180),"SMALL")})')
    if children(a,'sheet'):
        items.append('(commentGraphics '+annotation('PAGE INDEX ONLY - import each leaf EDIF separately (Lite).',(600,-height+300),'TEXT')+')')
    tech='(technology (numberDefinition (scale 1 (e 254 -7) (unit DISTANCE))) '+' '.join(f'(figureGroup {n} (pathWidth {w}) (textHeight {h}))' for n,w,h in [('GRAPHIC',6,50),('WIRE',0,50),('TEXT',0,50),('SMALL',0,40),('NETTEXT',0,50),('PIN',0,35)])+' (userData GRIDRESOLUTION (integer 50 50)))'
    top=f'(cell {safe(title)} (cellType GENERIC) (view SCHEMATIC (viewType SCHEMATIC) (interface) (contents (page PAGE1 (pageSize (rectangle (pt 0 {-height}) (pt {width} 0)))\n'+ '\n'.join(items)+'))))'
    text=f'(edif {safe(title)} (edifVersion 2 0 0) (edifLevel 0) (keywordMap (keywordLevel 0))\n(library DDI_ALL_001 (edifLevel 0) {tech}\n'+ '\n'.join(cells)+'\n'+top+f')\n(design {safe(title)} (cellRef {safe(title)} (libraryRef DDI_ALL_001))))\n'
    target=OUT/'edif'/f'{title}.edf'; target.write_text(text,encoding='ascii')
    report=validate(target,actual,instances,pincoords,source_ports)
    report.update(Sheet=title,SourceSHA256=checksum(file),EDIF_SHA256=checksum(target),Resistors=resistorrefs,Flags=len(flags),Wires=net_wire_count)
    assert report['Parts']<=60 and report['Nets']<=75
    return report, rows, partrows, flags


def identifier(x): return x[1] if isinstance(x,list) else x
def readable(x):
    if not isinstance(x,list): return x
    if x[0]=='rename': return x[2][1] if isinstance(x[2],list) else x[2]
    return x[1]


def edif_properties(x):
    return {readable(p[1]):one(p,'string')[1] for p in children(x,'property')}


def validate(file,expected,source,pincoords,source_ports):
    """Reparse emitted EDIF and check graph, ports, DNP, display targets and geometry."""
    t=parse(file.read_text(encoding='ascii')); lib=one(t,'library')
    cells={identifier(c[1]):c for c in children(lib,'cell')}
    top=cells[one(one(t,'design'),'cellRef')[1]]
    page=one(one(one(top,'view'),'contents'),'page')
    instances=children(page,'instance'); seen={}; names={}; emitted_pins={}; default_displays=0
    for inst in instances:
        ref=one(inst,'designator')[1]; names[identifier(inst[1])]=ref
        assert ref in source
        pr=edif_properties(inst); orig=props(source[ref])
        for key in ('Value','Population'): assert pr[key]==orig.get(key,'')
        assert pr['DNP']==one(source[ref],'dnp')[1]
        iface=one(one(cells[one(one(inst,'viewRef'),'cellRef')[1]],'view'),'interface')
        assert one(iface,'designator')[1]==ref
        assert edif_properties(iface)['Value']==orig['Value']
        sym=one(iface,'symbol')
        kd=one(sym,'keywordDisplay'); assert kd[1]=='designator'
        vd=one(sym,'propertyDisplay'); assert vd[1]==safe('Value')
        assert vd[1] in {identifier(p[1]) for p in children(iface,'property')}
        default_displays+=2
        trans=one(inst,'transform'); ox,oy=map(int,one(one(trans,'origin'),'pt')[1:]); rot=int(one(trans,'orientation')[1][1:])
        portdefs={identifier(p[1]):p for p in children(iface,'port')}
        for imp in children(sym,'portImplementation'):
            pd=portdefs[identifier(imp[1])]; num=one(pd,'designator')[1]
            coords=one(one(one(one(imp,'connectLocation'),'figure'),'dot'),'pt')[1:]
            x,y=rotate(tuple(map(int,coords)),rot)
            assert (ox+x,oy+y)==pincoords[(ref,num)]
            assert (edif_properties(pd)['PinName'],edif_properties(pd)['KiCadPinType'])==source_ports[(ref,num)]
            emitted_pins[(ref,num)]=identifier(imp[1])
        assert len(portdefs)==len(children(sym,'portImplementation'))
    reverse={v.rsplit('/',1)[-1]:v for v in expected.values() if not v.startswith('unconnected-')}
    for net in children(page,'net'):
        n=reverse[readable(net[1])]
        for p in one(net,'joined')[1:]:
            ref=names[one(p,'instanceRef')[1]]
            num=next(num for (r,num),pid in emitted_pins.items() if r==ref and pid==p[1])
            assert (ref,num) not in seen
            seen[(ref,num)]=n
    connected={k:v for k,v in expected.items() if not v.startswith('unconnected-')}
    assert seen==connected
    assert set(emitted_pins)==set(expected)
    assert set(names.values())=={r for r in source if not r.startswith('#')}
    return dict(Parts=len(instances),Nets=len(children(page,'net')),Pins=len(emitted_pins),NC=len(expected)-len(seen),DisplayDefinitions=default_displays,Status='PASS_LOCAL_ONLY')


def main():
    manifest={p.relative_to(SOURCE).as_posix():checksum(p) for p in SOURCE.rglob('*') if p.is_file()}
    for d in ('edif','checks','reference/converted','reference/kicad'): (OUT/d).mkdir(parents=True,exist_ok=True)
    verification=json.loads((OUT/'evidence/native/verification_summary.json').read_text(encoding='utf-8'))
    assert verification['status']=='SCHEMATIC_CHECKS_PASS_HARDWARE_HOLD', verification.get('status')
    xml=ET.parse(OUT/'evidence/native/verified_netlist.xml').getroot()
    native={(x.get('ref'),x.get('pin')):n.get('name') for n in xml.findall('./nets/net') for x in n.findall('node')}
    comps={c.get('ref'):{'value':c.findtext('value')} for c in xml.findall('./components/comp')}
    reports=[]; pins=[]; parts=[]; flags=[]
    for file in sorted(SOURCE.glob('*.kicad_sch')):
        report,r,p,f=compile_page(file,native,comps)
        reports.append(report); pins+=r; parts+=p; flags+=f
        csvfile(OUT/'checks'/f'{file.stem}_pins.csv',r,['Sheet','Reference','Pin','PinName','KiCadNet','CaptureNet','Population','PinType'])
        print(file.stem,report['Parts'],report['Nets'],report['Pins'],'PASS')
    assert {r['Reference'] for r in parts}==set(comps)
    assert {(r['Reference'],r['Pin']) for r in pins}==set(native)
    assert manifest=={p.relative_to(SOURCE).as_posix():checksum(p) for p in SOURCE.rglob('*') if p.is_file()}
    csvfile(OUT/'checks/ALL_PIN_NETS.csv',pins)
    csvfile(OUT/'checks/ALL_PART_PROPERTIES_UTF8.csv',parts)
    csvfile(OUT/'checks/KICAD_ERC_FLAGS.csv',flags)
    cross=collections.defaultdict(list)
    for r in pins:
        if r['CaptureNet']!='NC': cross[r['KiCadNet']].append(r)
    csvfile(OUT/'checks/CROSS_SHEET_NETS.csv',[dict(KiCadNet=n,Sheets=' | '.join(sorted({r['Sheet'] for r in rs})),Pins=' | '.join(r['Reference']+'.'+r['Pin'] for r in rs)) for n,rs in sorted(cross.items())])
    write_json(OUT/'checks/SOURCE_SHA256.json',manifest)
    total={'source':'R2_REPAIRED_008','pages':len(reports),'electrical_pages':35,'overview_pages':1,'parts':len(parts),'pins':len(pins),'nc_pins':sum(r['NC'] for r in reports),'resistors':sum(len(r['Resistors']) for r in reports),'source_files_unchanged':len(manifest),'display_definitions':sum(r['DisplayDefinitions'] for r in reports),'status':'PASS_LOCAL_ONLY_CAPTURE_IMPORT_NOT_TESTED','checks':['all original native components and pins covered exactly once','native graph vs source geometry and re-parsed EDIF graph','pin names, numbers, electrical type metadata, locations and rotations','values, DNP and population unchanged','two resolvable display definitions per real part','source file hashes unchanged','per-sheet Lite size limits'],'limitations':['36 independent EDIF documents, not an integrated Capture hierarchy','root page is a graphical index, not an electrical hierarchy','Capture display/import/ERC not tested locally','PWR_FLAG markers are graphics, not Capture ERC sources','19 NC pins remain unjoined with graphical NC marks; Capture DRC exemption not guaranteed','CIS and PCB footprint binding not migrated','MOSCATO placeholder only; no confidential implementation'],'sheets':reports}
    write_json(OUT/'checks/VALIDATION.json',total)
    print('TOTAL',json.dumps({k:v for k,v in total.items() if k not in ('sheets','checks','limitations')},ensure_ascii=False))


if __name__=='__main__': main()
