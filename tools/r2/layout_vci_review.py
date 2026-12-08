"""Review-only VCI page: B5_VCI + B7_VCI, unchanged parts and net connectivity."""
import collections, copy, csv, json, math, shutil, zipfile
import xml.etree.ElementTree as ET
from export_capture_all import ROOT, SOURCE, OUT as OLD, children, one, identifier, readable, safe, name, quoted, pt, disp, path, annotation, property_, checksum, write_json, csvfile, rotate
from build_capture_integrated import read, dump, props_edif
from render_capture_reference import Renderer

OUT=ROOT/'R2_VCI_LAYOUT_REVIEW_003'


def main():
    OUT.mkdir(exist_ok=True)
    before={p.relative_to(SOURCE).as_posix():checksum(p) for p in SOURCE.rglob('*') if p.is_file()}
    cells={}; rows=[]; tech=None
    for sheet in ('B5_VCI','B7_VCI'):
        tree=read((OLD/'edif'/f'{sheet}.edf').read_text());lib=one(tree,'library');tech=tech or copy.deepcopy(one(lib,'technology'))
        for c in children(lib,'cell'):
            if identifier(c[1])!=safe(sheet):cells[identifier(c[1])]=copy.deepcopy(c)
        with (OLD/'checks'/f'{sheet}_pins.csv').open(encoding='utf-8-sig') as f:rows+=list(csv.DictReader(f))
    expected={(r['Reference'],r['Pin']):r['KiCadNet'] for r in rows}
    refs={r[0] for r in expected}; assert len(refs)==22
    native=ET.parse(OLD/'evidence/native/verified_netlist.xml').getroot()
    native_pins={(node.get('ref'),node.get('pin')):net.get('name') for net in native.findall('./nets/net') for node in net.findall('node') if node.get('ref') in refs}
    assert native_pins==expected, 'VCI pin map differs from verified native KiCad netlist'
    with (OLD/'checks/ALL_PART_PROPERTIES_UTF8.csv').open(encoding='utf-8-sig') as f:parts={r['Reference']:r for r in csv.DictReader(f) if r['Reference'] in refs}
    # Coordinates below use a downwards Y axis for readability; EDIF is Y-up.
    placements={
      'U540':(5000,3000,0),'C540':(2200,3200,0),'C542':(3000,3200,0),
      'C543':(7000,3200,0),'C544':(7900,3200,0),'R547':(11000,2500,0),
      'R546':(9200,3800,0),'R545':(12800,3800,0),
      'R540':(9000,4900,0),'R541':(9000,5500,0),'R542':(9000,6600,0),'C546':(9900,5500,0),
      'R543':(2200,5000,0),'R544':(3000,5500,0),'C545':(4600,4700,0),
      'R720':(10600,5200,0),'R721':(11400,5200,0),'C721':(11000,5700,90),
      'U720':(11000,7000,0),'C720':(9000,7700,0),'C722':(9600,7700,0),'R722':(13500,5900,0)}
    ic={
     'U540':((4500,2200,5500,3800),{
      '9':((4200,2500),(4500,2500)),'10':((4200,2700),(4500,2700)),
      '7':((4200,3000),(4500,3000)),'5':((4200,3400),(4500,3400)),
      '1':((5800,2500),(5500,2500)),'2':((5800,2700),(5500,2700)),
      '3':((5800,3400),(5500,3400)),'8':((4600,4100),(4600,3800)),
      '6':((5000,4100),(5000,3800)),'4':((5300,4100),(5300,3800)),'11':((5500,4100),(5500,3800))}),
     'U720':((10300,6400,11700,7600),{
      '10':((10600,6100),(10600,6400)),'9':((11400,6100),(11400,6400)),
      '8':((10000,6500),(10300,6500)),'6':((10000,7000),(10300,7000)),
      '3':((12000,6500),(11700,6500)),'5':((12000,6900),(11700,6900)),
      '4':((12000,7200),(11700,7200)),'2':((12000,7500),(11700,7500)),
      '1':((10600,7900),(10600,7600)),'7':((11000,7900),(11000,7600))})}
    coords={};instances=[]
    for ref,(x,y,angle) in placements.items():
        cell=cells[safe(ref)];iface=one(one(cell,'view'),'interface');sym=one(iface,'symbol')
        if ref in ic:
            bounds,pins=ic[ref]
            def local(p):return (p[0]-x,y-p[1])
            sym[:]=['symbol',read(f'(figure GRAPHIC (rectangle {pt(local(bounds[:2]))} {pt(local(bounds[2:]))}))')]
            for pd in children(iface,'port'):
                num=one(pd,'designator')[1];loc,end=pins[num];a,b=local(loc),local(end)
                sym.append(read(f'(portImplementation {identifier(pd[1])} (connectLocation (figure GRAPHIC (dot {pt(a)}))) {path([a,b])})'))
                sym.append(read(annotation(num,local(((loc[0]+end[0])//2+25,(loc[1]+end[1])//2-35)),'PIN')))
                dx,dy=end[0]-loc[0],end[1]-loc[1]
                nloc=(end[0]+(40 if dx>0 else -40),end[1]) if dx else (end[0],end[1]+(65 if dy>0 else -65))
                just='CENTERLEFT' if dx>0 else 'CENTERRIGHT' if dx<0 else 'CENTERCENTER'
                sym.append(read(annotation(props_edif(pd)['PinName'],local(nloc),'PIN',just)))
        sym[:]=[s for s in sym if not isinstance(s,list) or s[0] not in ('keywordDisplay','propertyDisplay')]
        if ref=='U540': labels=[(5000,1900),(5000,2050)];just='CENTERCENTER'
        elif ref=='U720':labels=[(11000,6660),(11000,6820)];just='CENTERCENTER'
        elif ref=='R547':labels=[(11000,2050),(11000,2200)];just='CENTERCENTER'
        elif ref=='C721':labels=[(11000,5900),(11000,6020)];just='CENTERCENTER'
        else:labels=[(x+160,y-65),(x+160,y+65)];just='CENTERLEFT'
        for typ,k,p in [('keywordDisplay','designator',labels[0]),('propertyDisplay',safe('Value'),labels[1])]:
            local=rotate((p[0]-x,y-p[1]),-angle);sym.append(read(f'({typ} {k} {disp(local,"TEXT",just)})'))
        for imp in children(sym,'portImplementation'):
            pd=next(p for p in children(iface,'port') if identifier(p[1])==imp[1]);num=one(pd,'designator')[1]
            loc=one(one(one(one(imp,'connectLocation'),'figure'),'dot'),'pt')[1:]
            px,py=rotate(tuple(map(int,loc)),angle);coords[(ref,num)]=(x+px,y-py)
        pr=parts[ref];attributes=[property_('Value',pr['Value']),property_('Population',pr['Population']),property_('DNP','yes' if pr['Population']=='DNP' else 'no'),property_('SourceReference',ref),property_('SourceFootprint',pr['Footprint'])]
        instances.append(read(f'(instance {safe(ref)} (viewRef NORMAL (cellRef {safe(ref)})) (transform (orientation R{angle}) (origin (pt {x} {-y}))) (designator {quoted(ref)}) {" ".join(attributes)})'))
    assert set(coords)==set(expected)
    routes=collections.defaultdict(list);labels=collections.defaultdict(list);notes=[]
    short_to_full={n.rsplit('/',1)[-1]:n for n in expected.values()};assert len(short_to_full)==len(set(expected.values()))
    def p(ref,pin):return coords[(ref,str(pin))]
    def wire(net,*points):routes[short_to_full[net]].append(list(points))
    def label(net,x,y,just='CENTERLEFT'):
        labels[short_to_full[net]].append((x,y,just))
    def gnd(x,y):
        label('GND',x,y)
        notes.append(read('(commentGraphics '+path([(x-110,-y),(x+110,-y)])+' '+path([(x-70,-y-45),(x+70,-y-45)])+' '+path([(x-30,-y-90),(x+30,-y-90)])+')'))
    # Input supply and local decoupling.
    wire('CTRL_3V3',(900,2500),(4000,2500),p('U540',9));label('CTRL_3V3',900,2500)
    wire('CTRL_3V3',(4000,2500),(4000,2700),p('U540',10))
    for r in ('C540','C542'):
        x,y=p(r,1);wire('CTRL_3V3',(x,2500),(x,y));wire('GND',p(r,2),(x,3800));gnd(x,3800)
    wire('VCI_SRC',p('U540',1),(6000,2500),p('R547',1));label('VCI_SRC',6500,2500)
    wire('VCI_SRC',p('U540',2),(6000,2700),(6000,2500))
    for r in ('C543','C544'):
        x,y=p(r,1);wire('VCI_SRC',(x,2500),(x,y));wire('GND',p(r,2),(x,3800));gnd(x,3800)
    wire('VCI_DUT',p('R547',2),(14800,2500));label('VCI_DUT',14100,2500)
    # Default source feedback and optional remote link, both retained structurally.
    wire('VCI_SRC',(9200,2500),p('R546',1))
    wire('VCI_DUT',(12800,2500),p('R545',1))
    wire('VCI_FB_SEL',p('R546',2),(9200,4300),(12800,4300),p('R545',2))
    wire('VCI_FB_SEL',(9200,4300),(9000,4300),p('R540',1));label('VCI_FB_SEL',9100,4300)
    wire('VCI_FB_MID',p('R540',2),p('R541',1));label('VCI_FB_MID',9000,5200)
    wire('VCI_FB',p('R541',2),(9000,6000),p('R542',1))
    wire('VCI_FB',p('U540',3),(6200,3400),(6200,6000),(9000,6000));label('VCI_FB',6500,6000)
    wire('VCI_FB_SEL',(9900,4300),p('C546',1));wire('VCI_FB',p('C546',2),(9900,6000),(9000,6000))
    wire('GND',p('R542',2),(9000,7050));gnd(9000,7050)
    # Enable, power good, soft-start and grounds directly beside the LDO.
    wire('EN_VCI',p('U540',7),(3600,3000),(3600,4500),(1200,4500));label('EN_VCI',1200,4500)
    wire('EN_VCI',(2200,4500),p('R543',1));wire('GND',p('R543',2),(2200,5500));gnd(2200,5500)
    wire('PG_VCI',p('U540',5),(3900,3400),(3900,5900),(1200,5900));label('PG_VCI',1200,5900)
    wire('PG_VCI',p('R544',2),(3000,5900));wire('CTRL_3V3',(3000,5100),p('R544',1));label('CTRL_3V3',3000,5100)
    wire('VCI_NR_SS',p('U540',8),p('C545',1));label('VCI_NR_SS',4600,4300)
    wire('GND',p('C545',2),(4600,5200));gnd(4600,5200)
    for n in (6,4,11):x,y=p('U540',n);wire('GND',(x,y),(x,5400))
    wire('GND',(5000,5400),(5500,5400));gnd(5300,5400)
    # Kelvin paths descend from the shunt directly into INA228 input links.
    wire('VCI_SNS_SRC',p('R547',3),p('R720',1));label('VCI_SNS_SRC',10600,4600)
    wire('VCI_SNS_DUT',p('R547',4),p('R721',1));label('VCI_SNS_DUT',11400,4600)
    wire('VCI_INA_P',p('R720',2),p('U720',10));wire('VCI_INA_P',(10600,5700),p('C721',1))
    wire('VCI_INA_N',p('R721',2),p('U720',9));wire('VCI_INA_N',p('C721',2),(11400,5700))
    wire('VCI_SRC',(9500,6500),p('U720',8));label('VCI_SRC',9500,6500)
    wire('CTRL_3V3',p('U720',6),(9900,7000),(9900,7300),(8600,7300));label('CTRL_3V3',8600,7300)
    for r in ('C720','C722'):
        x,y=p(r,1);wire('CTRL_3V3',(x,7300),(x,y));wire('GND',p(r,2),(x,8200));gnd(x,8200)
    wire('GND',p('U720',1),(10600,8400),(11000,8400),p('U720',7));gnd(11000,8400)
    wire('ALERT_VCI_N',p('U720',3),(14800,6500));label('ALERT_VCI_N',14000,6500)
    wire('ALERT_VCI_N',p('R722',2),(13500,6500));wire('CTRL_3V3',(13500,5500),p('R722',1));label('CTRL_3V3',13500,5500)
    wire('I2C1_SCL',p('U720',5),(14800,6900));label('I2C1_SCL',14000,6900)
    wire('I2C1_SDA',p('U720',4),(14800,7200));label('I2C1_SDA',14000,7200)
    wire('I2C1_SDA',p('U720',2),(12500,7500),(12500,7200))
    # Validate actual drawn topology, not just the EDIF joined declarations.
    report=check_geometry(routes,labels,coords,expected)
    page=['page','VCI_COMPLETE',read('(pageSize (rectangle (pt 0 -11693) (pt 16535 0)))'),*instances,*notes]
    for net,paths in routes.items():
        ds=' '.join(disp((x,-y+45),'NETTEXT',j) for x,y,j in labels[net])
        short=net.rsplit('/',1)[-1]
        joined=[read(f'(portRef {safe(num)} (instanceRef {safe(ref)}))') for (ref,num),n in expected.items() if n==net]
        figs=[read(path([(x,-y) for x,y in points],'WIRE')) for points in paths]
        for x,y in report['junctions'][net]:figs.append(read(f'(figure WIRE (dot (pt {x} {-y})))'))
        if not ds:
            x,y=paths[0][0];ds=disp((x+70,-y+100),'NETTEXT')
        page.append(['net',read(f'(rename {safe(short)} (stringDisplay {quoted(short)} {ds}))'),['joined',*joined],*figs,read(property_('SourceNativeNet',net))])
    for text,x,y,style in [
      ('VCI / POWER + CURRENT MEASUREMENT / R2-008 connectivity',700,650,'TEXT'),
      ('Layout review 003 - 22 original parts / no value, pin-net or DNP changes',700,900,'TEXT'),
      ('CTRL 3.3 V -> TPS7A90 -> 100 ohm Kelvin shunt -> DUT',700,1200,'TEXT'),
      ('POWER PATH',700,1750,'TEXT'),('SOURCE FEEDBACK - R546 FIT / R545 DNP (fit exactly one)',6500,1700,'TEXT'),
      ('VBUS senses VCI_SRC, before shunt (unchanged).',10400,8900,'TEXT'),
      ('A1 = GND / A0 = SDA. C721 input filter capacitor remains DNP.',10400,9150,'SMALL'),
      ('DNP: R545, C546 and C721 remain electrically represented; population is unchanged.',700,9800,'TEXT'),
      ('Kelvin: logical pins 1/3 and 2/4 meet at the physical shunt pads; no new copper connection added here.',700,10100,'TEXT'),
      ('Same-name supply / ground labels connect. Non-junction wire crossings do not connect.',700,10400,'TEXT'),
      ('Review this standalone page first. The full 002 integrated project has not been replaced.',700,10800,'TEXT')]:page.append(read('(commentGraphics '+annotation(text,(x,-y),style)+')'))
    top=['cell','VCI_COMPLETE',['cellType','GENERIC'],['view','SCHEMATIC',['viewType','SCHEMATIC'],['interface'],['contents',page]]]
    tree=['edif','VCI_LAYOUT_REVIEW_003',['edifVersion','2','0','0'],['edifLevel','0'],['keywordMap',['keywordLevel','0']],['library','VCI_REVIEW',['edifLevel','0'],tech,*cells.values(),top],['design','VCI_LAYOUT_REVIEW_003',['cellRef','VCI_COMPLETE',['libraryRef','VCI_REVIEW']]]]
    target=OUT/'VCI_COMPLETE.edf';target.write_text(dump(tree)+'\n',encoding='ascii')
    reread=read(target.read_text());rrpage=one(one(one(next(c for c in children(one(reread,'library'),'cell') if c[1]=='VCI_COMPLETE'),'view'),'contents'),'page')
    actual={}
    for n in children(rrpage,'net'):
        for pr in one(n,'joined')[1:]:actual[(one(pr,'instanceRef')[1][2:],pr[1][2:])]=props_edif(n)['SourceNativeNet']
    assert actual==expected
    for inst in children(rrpage,'instance'):
        r=one(inst,'designator')[1];pr=props_edif(inst)
        assert pr['Value']==parts[r]['Value'] and pr['Population']==parts[r]['Population']
    assert before=={p.relative_to(SOURCE).as_posix():checksum(p) for p in SOURCE.rglob('*') if p.is_file()}
    csvfile(OUT/'PIN_NET_CHECK.csv',rows);csvfile(OUT/'PART_PROPERTIES.csv',list(parts.values()))
    summary={'status':'PASS_LOCAL_GRAPH_CAPTURE_IMPORT_NOT_TESTED','parts':len(refs),'pins':len(expected),'nets':len(routes),'wire_crossings_without_connection':report['crossings'],'source_files_unchanged':len(before),'source_pages':['B5_VCI','B7_VCI'],'dnp':['R545','C546','C721'],'checks':['actual routed wire geometry and named labels vs original netlist','reparsed EDIF joined connectivity vs original netlist','values and population preserved'],'edif_sha256':checksum(target)}
    write_json(OUT/'VALIDATION.json',summary)
    im=Renderer(target).render(OUT/'VCI_COMPLETE.svg');im.save(OUT/'VCI_COMPLETE.png')
    for s in ('B5_VCI','B7_VCI'):shutil.copy2(OLD/'reference/kicad'/f'DDI_Phase2_2_R2-{s}.svg',OUT/f'ORIGINAL_{s}.svg')
    print(json.dumps(summary,indent=2))


def check_geometry(routes,labels,pins,expected):
    segments=[(n,a,b) for n,paths in routes.items() for ps in paths for a,b in zip(ps,ps[1:])]
    for n,a,b in segments:assert a!=b and (a[0]==b[0] or a[1]==b[1]),(n,a,b)
    def on(p,a,b):return (b[0]-a[0])*(p[1]-a[1])==(b[1]-a[1])*(p[0]-a[0]) and min(a[0],b[0])<=p[0]<=max(a[0],b[0]) and min(a[1],b[1])<=p[1]<=max(a[1],b[1])
    parent={}
    def find(x):
        parent.setdefault(x,x)
        if parent[x]!=x:parent[x]=find(parent[x])
        return parent[x]
    def union(a,b):parent[find(a)]=find(b)
    points={p for _,a,b in segments for p in (a,b)}|set(pins.values())
    pointnets=collections.defaultdict(set);junctions=collections.defaultdict(list)
    for n,a,b in segments:
        for p in points:
            if on(p,a,b):union((n,a),(n,p));pointnets[p].add(n)
    for p,ns in pointnets.items():assert len(ns)==1,('accidental wire touch / T short',p,ns)
    for n,ls in labels.items():
        for x,y,_ in ls:
            # Labels may be text offsets; route association is checked via same-net nearest segment.
            near=[p for p in points if p[0]==x and abs(p[1]-y)<=150 and n in pointnets[p]]
            if (x,y) in pointnets and n in pointnets[(x,y)]:near=[(x,y)]
            if not near:
                near=[(x,y) for nn,a,b in segments if nn==n and on((x,y),a,b)]
            if near:
                p=near[0]
                for nn,a,b in segments:
                    if nn==n and on(p,a,b):union((n,p),(n,a))
                union((n,p),('label',n))
    groups=collections.defaultdict(set)
    for key,p in pins.items():
        n=expected[key];assert n in pointnets[p],('unwired pin',key,p,n)
        groups[find((n,p))].add(key)
    target=collections.defaultdict(set)
    for key,n in expected.items():target[n].add(key)
    assert {frozenset(v) for v in groups.values()}=={frozenset(v) for v in target.values()},('disconnected drawn net',list(groups.values()))
    crossings=[]
    for i,(n,a,b) in enumerate(segments):
        for m,c,d in segments[i+1:]:
            if n==m:continue
            if a[0]==b[0] and c[1]==d[1]:p=(a[0],c[1])
            elif a[1]==b[1] and c[0]==d[0]:p=(c[0],a[1])
            else:continue
            if on(p,a,b) and on(p,c,d):crossings.append({'point':p,'nets':[n,m]})
    for p,ns in pointnets.items():
        n=next(iter(ns));inc=sum(1 for nn,a,b in segments if nn==n and on(p,a,b))
        if inc>=2 and p not in pins.values():junctions[n].append(p)
    return {'junctions':junctions,'crossings':crossings}


if __name__=='__main__':main()
