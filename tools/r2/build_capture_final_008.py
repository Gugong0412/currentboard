"""Whole-design Capture grid/global-symbol update; PWR_RTN remains label-only.

Source schematics, original 005/006/007 exports and electrical design untouched.
"""
import collections, copy, csv, json, math, shutil, zipfile
from pathlib import Path
from types import SimpleNamespace
from PIL import Image, ImageDraw
from build_input_aux_grid_test import decode, grid_stats, axis_map, csvwrite, xy
from build_input_aux_power_symbols import power_cell
from build_capture_integrated import read, dump, flatten, props_edif
from build_capture_consolidated import geometry, on, transform_points, integrate, edif_tree
from export_capture_all import ROOT, children, one, identifier, safe, checksum, rotate, path, disp
from capture_value_display import validate_value_displays
from render_capture_reference import Renderer

OLD=ROOT/'R2_CAPTURE_CONSOLIDATED_005'
OUT=ROOT/'R2_CAPTURE_FINAL_008'
DOMAINS={'GND','GND_F','USB_GND'}
PRESERVED_DOMAINS=DOMAINS|{'PWR_RTN'}

def dumpfile(p,obj):p.write_text(dump(obj)+'\n',encoding='ascii',newline='\n')
def writejson(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def horizontal(fig):
    paths=children(fig,'path')
    if len(paths)!=1:return None
    pts=one(paths[0],'pointList')[1:]
    if len(pts)!=2:return None
    a,b=map(xy,pts)
    if a[1]!=b[1] or a[0]==b[0]:return None
    return tuple(sorted((a,b)))

def remove_ground_bars(tree):
    d=decode(tree);page=d[2];routes=d[6];labels=d[7];removed=[];anchors=[]
    # Wire-rendered symbols: top bar is at a named ground anchor.
    for net in children(page,'net'):
        name=props_edif(net)['SourceNativeNet']
        if name not in PRESERVED_DOMAINS:continue
        for x,y,_ in labels[name]:
            choices=[]
            for f in children(net,'figure'):
                p=horizontal(f)
                if p and p[0][0]<x<p[1][0] and y-300<=p[0][1]<=y and p[1][0]-p[0][0]<=500:
                    choices.append((p[0][1],p[1][0]-p[0][0],f,p))
            choices.sort(key=lambda t:t[0],reverse=True)
            if len(choices)<3 or choices[0][0]!=y:continue
            a,b,c=choices[:3]
            if not(a[0]>b[0]>c[0] and .45<=b[1]/a[1]<=.85 and .1<=c[1]/a[1]<=.5):continue
            for _,_,f,p in choices[:3]:
                net.remove(f);removed.append(dict(Net=name,Kind='WIRE_BAR',Coordinates=str(p)))
            anchors.append((name,x,y))
    # Older VCI-family symbols were already graphical, but not electrical objects.
    graphics=[(parent,f,horizontal(f)) for parent in children(page,'commentGraphics') for f in children(parent,'figure') if horizontal(f)]
    consumed=set()
    for parent,f,pts in graphics:
        if id(f) in consumed:continue
        a,b=pts;width=b[0]-a[0];cx=(a[0]+b[0])/2;y=a[1]
        if not 100<=width<=500:continue
        following=sorted([(pp,ff,ps) for pp,ff,ps in graphics if id(ff) not in consumed and ps[0][1]<y and y-300<=ps[0][1] and abs((ps[0][0]+ps[1][0])/2-cx)<=1.1],key=lambda t:t[2][0][1],reverse=True)
        if len(following)<2:continue
        b1,b2=following[:2];w1=b1[2][1][0]-b1[2][0][0];w2=b2[2][1][0]-b2[2][0][0]
        if not(.45<=w1/width<=.85 and .1<=w2/width<=.5):continue
        candidates=[]
        for n,rs in routes.items():
            if n not in PRESERVED_DOMAINS:continue
            for route in rs:
                for q in route:
                    if q[1]==y and abs(q[0]-cx)<=1.1:candidates.append((n,*q))
        candidates=set(candidates)
        assert len(candidates)==1,('ground graphic has no unique electrical anchor',pts,candidates)
        n,x,y=next(iter(candidates));anchors.append((n,x,y))
        for pp,ff,ps in [(parent,f,pts),b1,b2]:
            pp.remove(ff);consumed.add(id(ff));removed.append(dict(Net=n,Kind='GRAPHIC_BAR',Coordinates=str(ps)))
    for parent in list(children(page,'commentGraphics')):
        if len(parent)==1:page.remove(parent)
    return removed,anchors

def normalize(tree,extra_points):
    d=decode(tree);lib,cells,page,pins,local,origins,routes,labels,heights=d
    points=list(pins.values())+list(origins.values())+[p for ps in routes.values() for route in ps for p in route]+[(x,y) for ls in labels.values() for x,y,*_ in ls]+list(extra_points)
    # Keep any junction lying inside a diagonal segment as an explicit vertex.
    for net in children(page,'net'):
        for f in children(net,'figure'):
            for pat in children(f,'path'):
                plist=one(pat,'pointList');old=[xy(p) for p in plist[1:]];new=[]
                for a,b in zip(old,old[1:]):
                    pts=sorted(set(p for p in points if on(p,a,b)),key=lambda p:(p[0]-a[0])**2+(p[1]-a[1])**2)
                    new+=pts[:-1]
                new.append(old[-1]);plist[1:]=[['pt',str(x),str(y)] for x,y in new]
    mx,xmap=axis_map([p[0] for p in points]);my,ymap=axis_map([p[1] for p in points]);mapping=lambda x,y:(mx(x),my(y))
    old_label_positions={id(nd):[(ndis,xy(one(one(ndis,'origin'),'pt')),heights[ndis[1]]) for ndis in children(nd[1][2],'display')] for nd in children(page,'net')}
    for inst in children(page,'instance'):
        ref=one(inst,'designator')[1];tr=one(inst,'transform');ox,oy=origins[ref];nx,ny=mapping(ox,oy);angle=int(one(tr,'orientation')[1][1:])
        iface=one(one(cells[one(one(inst,'viewRef'),'cellRef')[1]],'view'),'interface')
        def xf(x,y):
            a,b=rotate((x,y),angle);return (mx(ox+a)-nx,my(oy+b)-ny)
        pp=[p for k,p in pins.items() if k[0]==ref]
        if len(pp)==2:
            a,b=pp;ta=mapping(*a);tb=mapping(*b);vx,vy=b[0]-a[0],b[1]-a[1];wx,wy=tb[0]-ta[0],tb[1]-ta[1]
            den=vx*vx+vy*vy;real=(vx*wx+vy*wy)/den;imag=(vx*wy-vy*wx)/den
            def xf(x,y):
                px,py=rotate((x,y),angle);px+=ox-a[0];py+=oy-a[1]
                return (round(ta[0]+real*px-imag*py)-nx,round(ta[1]+imag*px+real*py)-ny)
        transform_points(iface,xf)
        one(one(tr,'origin'),'pt')[1:]=[str(nx),str(ny)];one(tr,'orientation')[1]='R0'
    for item in page[2:]:
        if item[0]!='instance':transform_points(item,mapping)
    for net in children(page,'net'):
        for nd,(x,y),oldheight in old_label_positions[id(net)]:
            ax,ay=mapping(x,y-oldheight);height=max(50,round(oldheight/50)*50)
            fg=next(f for f in children(one(lib,'technology'),'figureGroup') if f[1]==nd[1]);one(fg,'textHeight')[1]=str(height)
            one(one(nd,'origin'),'pt')[1:]=[str(ax),str(ay+height)]
    for u in children(one(lib,'technology'),'userData'):
        if u[1]=='GRIDRESOLUTION':one(u,'integer')[1:]=['50','50']
    # Both corners are display bounds, not electrical connection points.
    size=one(one(page,'pageSize'),'rectangle')
    for p in children(size,'pt'):p[1:]=[str(math.ceil(int(v)/50)*50 if int(v)>0 else math.floor(int(v)/50)*50) for v in p[1:]]
    return d,mapping,xmap,ymap

def place_powers(tree,original_anchors,mapping,name):
    d=decode(tree);lib,cells,page,pins,local,origins,routes,labels,heights=d
    nets={props_edif(n)['SourceNativeNet']:n for n in children(page,'net')}
    placements=[];allanchors=collections.defaultdict(set)
    for net,x,y in original_anchors:
        if net in DOMAINS:allanchors[net].add(mapping(x,y))
    # Existing graphical terminal locations take priority over labels at mid-wire.
    for net in DOMAINS:
        pts={p for rs in routes.get(net,[]) for p in rs}|allanchors[net]|{(x,y) for x,y,_ in labels.get(net,[])}
        parent={p:p for p in pts}
        def find(p):
            while parent[p]!=p:parent[p]=parent[parent[p]];p=parent[p]
            return p
        for rs in routes.get(net,[]):
            for a,b in zip(rs,rs[1:]):
                for p in pts:
                    if on(p,a,b):parent[find(p)]=find(a)
        for x,y,_ in labels.get(net,[]):
            candidates=[p for p in allanchors[net] if find(p)==find((x,y))]
            if not candidates:allanchors[net].add((x,y))
    for net in sorted(allanchors):
        for idx,(x,y) in enumerate(sorted(allanchors[net]),1):
            ref=f'PWR_{name}_{net}_{idx:02d}';angle=0
            # Prefer glyph outside a horizontal stub rather than into an IC pin.
            ends=[]
            for route in routes[net]:
                for a,b in zip(route,route[1:]):
                    if a==(x,y):ends.append(b)
                    if b==(x,y):ends.append(a)
            if ends and all(q[1]==y and q[0]>x for q in ends):angle=270
            elif ends and all(q[1]==y and q[0]<x for q in ends):angle=90
            # Same J100 / neighboring U100 adjustments accepted in 007.
            if name=='P01_INPUT_AUX':
                if (x,y)==(2150,-2650):
                    nx,ny=2300,-3800;nets[net].append(read(path([(x,y),(nx,y),(nx,ny)],'WIRE')));x,y=nx,ny;angle=0
                if (x,y)==(5100,-5950):angle=270
            page.append(read(f'''(instance {ref} (viewRef NORMAL (cellRef R2_POWER_{net}))
             (transform (orientation R{angle}) (origin (pt {x} {y}))) (designator "{ref}")
             (property (rename X_Value "Value") (string "{net}"))
             (property Population (string "VIRTUAL_POWER_SYMBOL"))
             (property SourceRole (string "GLOBAL_SYMBOL_NOT_A_PCB_COMPONENT")))'''))
            one(nets[net],'joined').append(read(f'(portRef P (instanceRef {ref}))'))
            placements.append(dict(Page=name,Instance=ref,Net=net,X=x,Y=y,Rotation=angle))
        if net in nets:nets[net][1][2][:]=nets[net][1][2][:2]
    return placements

def page_model(tree,name,physical):
    d=decode(tree);lib,cells,page,pins,local,origins,routes,labels,heights=d
    vnative={};pl=[];labels=copy.deepcopy(labels);physical_refs={r for r,p in physical}
    insts={identifier(i[1]):i for i in children(page,'instance')}
    for net in children(page,'net'):
        n=props_edif(net)['SourceNativeNet']
        for p in one(net,'joined')[1:]:
            ii=children(p,'instanceRef')
            if not ii:continue
            inst=insts[ii[0][1]];ref=one(inst,'designator')[1]
            if ref in physical_refs:continue
            cell=cells[one(one(inst,'viewRef'),'cellRef')[1]];assert props_edif(cell)['ORCADVIEWTYPE']=='GLOBAL_SYMBOL'
            iface=one(one(cell,'view'),'interface');port=one(iface,'port');domain=props_edif(port)['IMPLICITPORTCLASS']
            assert domain==n and domain in DOMAINS and props_edif(inst)['Value']==domain
            assert p[1]=='P';vnative[ref,'1']=n;x,y=pins[ref,'1'];labels[n].append((x,y,'CENTERLEFT'))
    expected={k:n for k,n in {**physical,**vnative}.items() if not n.startswith('unconnected-')}
    assert set(pins)==set(physical)|set(vnative)
    check=geometry(dict(title=name,pins=pins,routes=routes,labels=labels),expected)
    assert all(s['off_grid']==0 for s in grid_stats(d).values()),(name,grid_stats(d))
    # PWR_RTN has labels and no implicit global/power symbol.
    assert not any(n=='PWR_RTN' for n in vnative.values())
    return d,vnative,labels,check

def fix_root(tree):
    lib=one(tree,'library');cells={identifier(c[1]):c for c in children(lib,'cell')}
    root=cells['R2_CONSOLIDATED'];page=one(one(one(root,'view'),'contents'),'page')
    pins={};expected={};routes=collections.defaultdict(list);labels=collections.defaultdict(list)
    insts={identifier(i[1]):i for i in children(page,'instance')}
    for iid,inst in insts.items():
        iface=one(one(cells[one(one(inst,'viewRef'),'cellRef')[1]],'view'),'interface');ox,oy=xy(one(one(one(inst,'transform'),'origin'),'pt'))
        for imp in children(one(iface,'symbol'),'portImplementation'):
            x,y=xy(one(one(one(one(imp,'connectLocation'),'figure'),'dot'),'pt'));pins[iid,imp[1]]=(ox+x,oy+y)
    for net in children(page,'net'):
        n=props_edif(net)['SourceNativeNet'];net[1][2][:]=net[1][2][:2]
        for f in children(net,'figure'):
            transform_points(f,lambda x,y:(round(x/50)*50,round(y/50)*50))
            for pat in children(f,'path'):
                ps=[xy(p) for p in one(pat,'pointList')[1:]];routes[n].append(ps);x,y=ps[-1];labels[n].append((x,y,'CENTERLEFT'))
                net[1][2].append(read(disp((x,y+100),'ROOT_NET','CENTERLEFT')))
        for pr in one(net,'joined')[1:]:expected[one(pr,'instanceRef')[1],pr[1]]=n
    assert all(x%50==0 and y%50==0 for x,y in pins.values())
    check=geometry(dict(title='ROOT',pins=pins,routes=routes,labels=labels),expected)
    return check

def main():
    for sub in ['edif','checks','reference/before','reference/after','reference/qa']:(OUT/sub).mkdir(parents=True,exist_ok=True)
    originals=[p for folder in ['R2_REPAIRED_008','R2_CAPTURE_CONSOLIDATED_005','R2_CAPTURE_INPUT_AUX_GRID_006','R2_CAPTURE_INPUT_AUX_POWER_007'] for p in (ROOT/folder).rglob('*') if p.is_file()]
    before={p.relative_to(ROOT).as_posix():checksum(p) for p in originals}
    native={(r['Reference'],r['Pin']):r['ResolvedNet'] for r in csv.DictReader((OLD/'checks/FLATTENED_PIN_NETS.csv').open(encoding='utf-8-sig'))}
    oldfull=read((OLD/'R2_ALL_CONSOLIDATED.edf').read_text(encoding='ascii'));baseflat,baseprops,_=flatten(oldfull,native)
    pages=[];power_placements=[];reports=[];allremoved=[];pin_changes=[];virtual={};tech=None
    titles={r['Page']:r['Title'] for r in csv.DictReader((OLD/'checks/PAGE_MAP.csv').open(encoding='utf-8-sig'))}
    for file in sorted((OLD/'edif').glob('*.edf')):
        name=file.stem;source=ROOT/'R2_CAPTURE_INPUT_AUX_GRID_006/INPUT_AUX_GRID_006.edf' if name=='P01_INPUT_AUX' else file
        tree=read(source.read_text(encoding='ascii'));original=copy.deepcopy(tree);d0=decode(tree)
        physical={k:native[k] for k in d0[3]};refs=set(d0[5])
        removed,anchors=remove_ground_bars(tree)
        d,mapping,xmap,ymap=normalize(tree,[(x,y) for _,x,y in anchors])
        lib=one(tree,'library');tp=one(lib,'technology');tp.append(read('(figureGroup POWER_TEXT (pathWidth 0) (textHeight 70))'))
        for net in sorted(DOMAINS):lib.insert(-1,power_cell(net))
        placements=place_powers(tree,anchors,mapping,name);power_placements+=placements
        target=OUT/'edif'/file.name;dumpfile(target,tree);parsed=read(target.read_text(encoding='ascii'))
        after,vnative,labs,check=page_model(parsed,name,physical);virtual.update(vnative)
        flat,props,_=flatten(parsed,{**physical,**vnative})
        assert {k:v for k,v in props.items() if k in refs}=={k:baseprops[k] for k in refs}
        clean=copy.deepcopy(parsed);cp=decode(clean)[2]
        for inst in list(children(cp,'instance')):
            if one(inst,'designator')[1] not in refs:cp.remove(inst)
        assert validate_value_displays(clean)==validate_value_displays(original)
        for ref in refs:
            cid=next(cid for cid,c in d0[1].items() if not children(one(c,'view'),'contents') and one(one(c,'view'),'interface') and children(one(one(c,'view'),'interface'),'designator') and one(one(one(c,'view'),'interface'),'designator')[1]==ref)
            assert children(one(one(d0[1][cid],'view'),'interface'),'port')==children(one(one(after[1][cid],'view'),'interface'),'port')
        for k in physical:pin_changes.append(dict(Page=name,Reference=k[0],Pin=k[1],Net=native[k],OldX=d0[3][k][0],OldY=d0[3][k][1],NewX=after[3][k][0],NewY=after[3][k][1]))
        allremoved +=[dict(Page=name,**r) for r in removed]
        page=after[2];size=one(one(page,'pageSize'),'rectangle');corners=[xy(p) for p in children(size,'pt')];width=max(x for x,y in corners)-min(x for x,y in corners);height=max(y for x,y in corners)-min(y for x,y in corners)
        cells=[copy.deepcopy(c) for cid,c in after[1].items() if not cid.startswith('R2_POWER_') and not children(one(c,'view'),'contents')]
        top=copy.deepcopy(after[1][one(one(parsed,'design'),'cellRef')[1]])
        pages.append(dict(name=name,title=titles[name],cell=top,cells=cells,refs=list(props),pins={k:(x,-y) for k,(x,y) in after[3].items()},routes={n:[[(x,-y) for x,y in ps] for ps in rs] for n,rs in after[6].items()},labels={n:[(x,-y,j) for x,y,j in ls] for n,ls in labs.items()},width=width,height=height))
        if tech is None:tech=copy.deepcopy(one(after[0],'technology'))
        # Merge only changed net styles; unchanged styles must not overwrite previous pages.
        for net in children(page,'net'):
            for display in children(net[1][2],'display'):
                fg=next(f for f in children(one(after[0],'technology'),'figureGroup') if f[1]==display[1]);existing=next(f for f in children(tech,'figureGroup') if f[1]==display[1]);existing[:]=copy.deepcopy(fg)
        reports.append(dict(Page=name,Parts=len(physical and refs),Pins=len(physical),PowerSymbols=len(vnative),RemovedGroundStrokes=len(removed),GridBefore=grid_stats(d0),GridAfter=grid_stats(after),Geometry=check,PhysicalPinsMoved=sum(after[3][k]!=d0[3][k] for k in physical)))
        writejson(OUT/'checks'/f'{name}_AXIS_MAP.json',dict(x=xmap,y=ymap))
        shutil.copyfile(OLD/'reference/converted'/f'{name}.svg',OUT/'reference/before'/f'{name}.svg')
        print(name,'PASS',len(physical),'pins;',len(vnative),'power symbols;',len(removed),'strokes removed',flush=True)
    tech.append(read('(figureGroup ROOT_NET (pathWidth 0) (textHeight 100))'))
    pages[0]['cells'] +=[power_cell(n) for n in sorted(DOMAINS)]
    b=SimpleNamespace(pages=pages,tech=tech,native={**native,**virtual})
    tree,ports=integrate(b);tree[1]='R2_CAPTURE_FINAL_008';one(tree,'design')[1]='R2_CAPTURE_FINAL_008'
    rootcheck=fix_root(tree)
    target=OUT/'R2_ALL_FINAL_008.edf';dumpfile(target,tree);parsed=read(target.read_text(encoding='ascii'))
    flat,props,count=flatten(parsed,b.native)
    assert {k:p for k,p in props.items() if k in baseprops}==baseprops
    assert [p for p in flat if p['Reference'] in baseprops]==baseflat
    assert count==13 and len(baseprops)==379 and len(native)==1035
    assert sum(p['Value']=='INA228AIDGSR' for p in baseprops.values())==12
    # Decode each serialized full-design page too (font/global/port integration check).
    lib=one(parsed,'library');allcells={identifier(c[1]):c for c in children(lib,'cell')}
    for p in pages:
        sub=copy.deepcopy(parsed);one(one(sub,'design'),'cellRef')[1]=safe(p['name'])
        localnative={k:n for k,n in native.items() if k[0] in p['refs']}
        ad,vn,lab,chk=page_model(sub,p['name'],localnative)
        assert chk==next(r['Geometry'] for r in reports if r['Page']==p['name'])
        # Every hierarchical port lands on a wire of its declared net, on-grid.
        for imp in children(ad[2],'portImplementation'):
            x,y=xy(one(one(one(one(imp,'connectLocation'),'figure'),'dot'),'pt'));assert x%50==0 and y%50==0
            nn=next(props_edif(n)['SourceNativeNet'] for n in children(ad[2],'net') if ['portRef',imp[1]] in one(n,'joined'))
            assert any(on((x,y),a,b) for ps in ad[6][nn] for a,b in zip(ps,ps[1:]))
        Renderer(target,safe(p['name'])).render(OUT/'reference/after'/f'{p["name"]}.svg').save(OUT/'reference/qa'/f'{p["name"]}.png')
    Renderer(target).render(OUT/'reference/after/ROOT.svg').save(OUT/'reference/qa/ROOT.png')
    shutil.copyfile(OLD/'reference/converted/ROOT.svg',OUT/'reference/before/ROOT.svg')
    # Negative hierarchy tests: disconnect one page, then short distinct nets.
    for kind in ('open','short'):
        bad=copy.deepcopy(parsed);rpage=one(one(one(next(c for c in children(one(bad,'library'),'cell') if identifier(c[1])=='R2_CONSOLIDATED'),'view'),'contents'),'page');nets=children(rpage,'net');g=next(n for n in nets if props_edif(n)['SourceNativeNet']=='GND')
        if kind=='open':one(g,'joined').pop()
        else:one(g,'joined').append(copy.deepcopy(one(next(n for n in nets if props_edif(n)['SourceNativeNet']=='PWR_RTN'),'joined')[1]))
        try:flatten(bad,b.native)
        except AssertionError:pass
        else:raise AssertionError('undetected mutation: '+kind)
    assert before=={p.relative_to(ROOT).as_posix():checksum(p) for p in originals}
    csvwrite(OUT/'checks/PHYSICAL_PIN_NETS.csv',[p for p in flat if p['Reference'] in baseprops]);csvwrite(OUT/'checks/POWER_SYMBOLS.csv',power_placements);csvwrite(OUT/'checks/REMOVED_GROUND_STROKES.csv',allremoved);csvwrite(OUT/'checks/PIN_GRID_BEFORE_AFTER.csv',pin_changes);csvwrite(OUT/'checks/HIERARCHICAL_PORTS.csv',ports)
    shutil.copyfile(OLD/'checks/ALL_PART_PROPERTIES.csv',OUT/'checks/ALL_PART_PROPERTIES.csv')
    writejson(OUT/'checks/SOURCE_SHA256.json',before);writejson(OUT/'checks/PAGE_VALIDATION.json',reports)
    summary=dict(status='PASS_STATIC_FULL_DESIGN_TARGET_CAPTURE_IMPORT_PENDING',physical_parts=379,physical_pins=1035,measurement_channels=12,functional_pages=12,total_pages=13,power_symbols=len(virtual),power_domains=sorted(DOMAINS),pwr_rtn_power_symbols=0,pwr_rtn_label_only=True,grid_mil=50,connectivity_unchanged=True,component_properties_unchanged=True,source_files_unchanged=len(before),removed_ground_strokes=len(allremoved),root_geometry=rootcheck,negative_tests=['hierarchy open rejected','GND to PWR_RTN short rejected'],edif_sha256=checksum(target),capture_runtime='User reported INPUT_AUX 007 working; complete 008 import not yet verified',limitations=['Capture 17.2 DSN/netlist/DRC pending','No electrical design changes','MOSCATO public placeholder unchanged'])
    writejson(OUT/'checks/VALIDATION.json',summary)
    make_viewer(pages,summary)
    docs(summary)
    package()
    print(json.dumps(summary,ensure_ascii=False,indent=2))

def make_viewer(pages,summary):
    # Simple self-contained viewer with all twelve pages plus root; no CDN dependencies.
    data=[dict(name=p['name'],title=p['title']) for p in pages]+[dict(name='ROOT',title='ROOT / 12 functional pages')]
    html='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>R2 Capture 전체 수정본008</title><style>body{margin:0;font:15px/1.6 system-ui;background:#edf3f8;color:#19374d}header{padding:20px;background:white}h1{margin:0 0 10px;font-size:25px}button,select{font:inherit;padding:8px;margin:4px}a{color:#13658f;margin-right:15px}nav{padding:8px;background:#dbe8f1;display:flex;gap:5px;flex-wrap:wrap}nav button.active{background:#175d80;color:white}.panels{display:grid;grid-template-columns:1fr;gap:12px;padding:12px}.compare{grid-template-columns:1fr 1fr}section{min-width:0;background:white}h2{font-size:16px;padding:10px;margin:0}.scroll{height:72vh;overflow:auto;border-top:1px solid #c4d4e0}img{display:block;width:100%;max-width:none}.note{background:#fff2d7;padding:10px}[hidden]{display:none!important}@media(max-width:850px){.compare{grid-template-columns:1fr}.scroll{height:55vh}}</style><header><h1>R2 · 전체 Capture 수정본 008</h1><p>50 mil 그리드 · GND/GND_F/USB_GND 전원 심볼 · PWR_RTN은 배선+넷 라벨 · 12채널/379개 부품 연결 유지</p><p class="note">이 그림은 EDIF 자체 렌더링입니다. 전체008의 실제 Capture import/편집/DRC는 확인이 필요합니다.</p><p><a href="R2_ALL_FINAL_008.edf">전체 한 번에 import할 EDIF</a><a href="README_KO.txt">사용법·변경 기록</a><a href="checks/VALIDATION.json">검증</a><a id="single">현재 페이지 EDIF</a></p><label><input type="checkbox" id="compare"> 005 원본과 비교</label><label>확대 <select id="zoom"><option>100</option><option>150</option><option>200</option><option>300</option></select>%</label></header><nav id="tabs"></nav><div class="panels" id="panels"><section id="oldpanel" hidden><h2>기존005</h2><div class="scroll"><img id="old" alt="기존005 회로"></div></section><section><h2 id="title"></h2><div class="scroll"><img id="new" alt="수정008 회로"></div></section></div><script>const pages=__DATA__;const tabs=document.querySelector('#tabs');function show(n){const p=pages.find(p=>p.name===n);document.querySelector('#title').textContent='수정008 — '+p.title;document.querySelector('#new').src='reference/after/'+n+'.svg';document.querySelector('#old').src='reference/before/'+n+'.svg';const a=document.querySelector('#single');a.href=n==='ROOT'?'R2_ALL_FINAL_008.edf':'edif/'+n+'.edf';a.textContent=n==='ROOT'?'전체 EDIF':'현재 페이지 EDIF';for(const b of tabs.children)b.classList.toggle('active',b.dataset.name===n);history.replaceState(null,'','#'+n)}for(const p of pages){const b=document.createElement('button');b.textContent=p.name.replace('P','').replaceAll('_',' ');b.dataset.name=p.name;b.onclick=()=>show(p.name);tabs.appendChild(b)}document.querySelector('#compare').onchange=e=>{document.querySelector('#oldpanel').hidden=!e.target.checked;document.querySelector('#panels').classList.toggle('compare',e.target.checked)};document.querySelector('#zoom').onchange=e=>{for(const id of ['new','old'])document.querySelector('#'+id).style.width=e.target.value+'%'};show(pages.some(p=>p.name===location.hash.slice(1))?location.hash.slice(1):pages[0].name);</script></html>'''
    (OUT/'COMPARE.html').write_text(html.replace('__DATA__',json.dumps(data)),encoding='utf-8',newline='\n')
    writejson(OUT/'checks/VIEWER_PAGES.json',data)
    tiles=[]
    for p in data:
        im=Image.open(OUT/'reference/qa'/f'{p["name"]}.png').convert('RGB');im.thumbnail((620,420));tile=Image.new('RGB',(640,460),'white');tile.paste(im,((640-im.width)//2,30));ImageDraw.Draw(tile).text((12,8),p['name'],fill='#173247');tiles.append(tile)
    for i in range(0,len(tiles),4):
        sheet=Image.new('RGB',(1280,920),'#dce6ee')
        for j,t in enumerate(tiles[i:i+4]):sheet.paste(t,((j%2)*640,(j//2)*460))
        sheet.save(OUT/'reference/qa'/f'CONTACT_{i//4+1}.png')

def docs(s):
    text=f'''# R2 전체 Capture 수정본 008

## 회사 PC에서 사용할 파일

`R2_ALL_FINAL_008.edf` 하나를 새 Capture 17.2 프로젝트로 import하세요.
12개 기능 페이지와 ROOT 1개가 함께 들어갑니다. 각 페이지를 따로 import할 필요는 없습니다.
개별 확인용 파일은 `edif/`에 있습니다. 기존005/006/007 DSN/cache를 덮어쓰지 않는 별도 프로젝트에서 시작하세요.
이전 INPUT_AUX에서 확인한 importer 설정을 사용하고 최소 pin spacing/배선 그리드는0.050 inch(50mil)로 설정합니다.

## 적용 범위

- 전체12개 기능 페이지의 부품 핀·배치·wire vertex·net label 접속점·계층 포트를50mil로 정렬했습니다.
- 동일 좌표는 같이 옮기고, 서로 다른 좌표는 합치지 않습니다. 이미 맞는 좌표는 최대한 유지합니다.
- GND, GND_F, USB_GND는 전기적 접속점을 가진 GLOBAL_SYMBOL입니다. 세 이름은 서로 다른 넷입니다.
- **PWR_RTN은 모든 페이지에서 전원/접지 심볼을 사용하지 않고 wire+넷 라벨로만 연결합니다.** ROOT의 계층 연결은 유지합니다.
- 기존 접지 모양용 wire/graphic stroke {s['removed_ground_strokes']}개를 제거하고 실제 접지 심볼 {s['power_symbols']}개로 교체했습니다.
- 부품 Value 표시, 지그재그 저항, 기능별 통합12페이지 구조는 유지했습니다.
- 기존379개 부품/1035핀/12 INA228채널 연결·Value·MPN·Population(DNP 포함)·논리 pin 정의를 보존했습니다.
- VGL1/2 polling, DIG/VCI SRC feedback, MOSCATO 공개 placeholder와 회로 값은 변경하지 않았습니다. 데이터시트 검토보고서의 미승인 변경안은 적용하지 않았습니다.

## 확인 순서

1. INPUT_AUX에서 U100 RTN/EP 및R103/C101 하단에 **PWR_RTN 글자만** 있는지 확인합니다. GND와 연결하면 안 됩니다.
2. VBAT_CTRL, VDDI_GROUP, MCU, VGL 등에서 부품을 옮기지 않고 핀에 새 wire를 연결할 수 있는지 확인합니다. 확인용 wire는 undo합니다.
3. 접지 그림은 한 객체로 선택되고, 일반 PCB 부품이 아닌 전원 심볼로 인식되어야 합니다.
4. GND_F/USB_GND가 GND로 합쳐지지 않는지 highlighting과 netlist로 확인합니다. 가상접지객체가 PCB/BOM 부품으로 나타나면 사용을 멈추고 import 로그를 확인합니다.
5. 전체 DSN의 DRC 및 export netlist를 원본과 비교합니다. 원본 비교표는checks/PHYSICAL_PIN_NETS.csv입니다. Capture 형식 차이에 따른 이름/계층 표현은 고려해야 합니다.

## 검증과 한계

실제 전체 출력 EDIF를 다시 읽고 계층을 평탄화해 원본1035핀의 연결을 비교했습니다. 개별 파일과 전체 파일 각각의 핀/배선 도형도 확인했습니다.
GND↔PWR_RTN 단락 및 계층 연결 누락을 의도적으로 만든 음성 대조에서 검출을 확인했습니다.
기존 원본 파일{s['source_files_unchanged']}개의 hash가 변하지 않았습니다.
사용자가 INPUT_AUX007의 적용을 확인했지만 **전체008의 Capture17.2 import/DSN/DRC는 이 PC에서 실행하지 않았습니다.** 미리보기는 EDIF 렌더링이며 Capture 화면이 아닙니다.

## 파일 안내

- COMPARE.html: 005/008 페이지별 비교, 확대
- reference/after/: 전체 EDIF에서 렌더링한 SVG
- checks/VALIDATION.json 및PAGE_VALIDATION.json: 전체/페이지별 검증
- checks/POWER_SYMBOLS.csv: 실제전원심볼 위치 및접지도메인
- checks/PIN_GRID_BEFORE_AFTER.csv: 원래핀과정렬후좌표
- checks/ALL_PART_PROPERTIES.csv: 기존부품속성(변경없음)
- checks/SOURCE_SHA256.json: 원본보존 hash

## 변경 기록

005: 12개기능페이지 통합 → 006: INPUT_AUX 그리드수정 → 007: INPUT_AUX 전원심볼시험 → **008: 전체페이지 적용 + PWR_RTN 라벨전용 처리**.
이전파일은비교·복구용으로보존했습니다.
'''
    (OUT/'README_KO.md').write_text(text,encoding='utf-8',newline='\n');(OUT/'README_KO.txt').write_text(text,encoding='utf-8',newline='\n')

def package():
    files=sorted(p for p in OUT.rglob('*') if p.is_file() and p.name!='PACKAGE_SHA256.json')
    writejson(OUT/'PACKAGE_SHA256.json',{p.relative_to(OUT).as_posix():checksum(p) for p in files})
    with zipfile.ZipFile(ROOT/'R2_Capture17_Full_008.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob('*')):
            if p.is_file():z.write(p,OUT.name+'/'+p.relative_to(OUT).as_posix())

if __name__=='__main__':main()
