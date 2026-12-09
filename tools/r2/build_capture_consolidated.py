"""Build connected, consolidated Capture pages while preserving R2-008 connectivity."""
import collections, copy, csv, json, math, re, shutil, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
from export_capture_all import ROOT,SOURCE,OUT as OLD,children,one,identifier,readable,safe,quoted,pt,disp,path,annotation,property_,checksum,write_json,csvfile,rotate
from build_capture_integrated import read,dump,props_edif,flatten
from capture_value_display import repair_value_displays,validate_value_displays
from render_capture_reference import Renderer
from layout_vci_review import check_geometry

OUT=ROOT/'R2_CAPTURE_CONSOLIDATED_005'
LAYOUTS=ROOT/'R2_BLOCK_GUIDE/schematics'

def tag(e):return e.tag.rsplit('}',1)[-1]
def point(e):return (round(float(e.get('cx'))*10),round(float(e.get('cy'))*10))
def points(e):return [tuple(round(float(v)*10) for v in p.split(',')) for p in e.get('points').split()]
def scaled(value,scale):return math.floor(value*scale+0.50000001)

def extract_svg(file):
    root=ET.parse(file).getroot(); nodes=list(root)
    w,h=map(float,root.get('viewBox').split()[2:])
    pins={};routes=collections.defaultdict(list);labels=collections.defaultdict(list);groups={};current=None
    for e in nodes:
        if e.get('data-ref'):
            current=e.get('data-ref');groups[current]=[]
        elif current:groups[current].append(e)
    for e in root.iter():
        if e.get('data-pin'):
            key=tuple(e.get('data-pin').split('.'));pins[key]=point(e)
        if tag(e)=='polyline' and e.get('data-net') and e.get('data-net')!='NC':
            ps=[]
            for p in points(e):
                if not ps or p!=ps[-1]:ps.append(p)
            if len(ps)>1:routes[e.get('data-net')].append(ps)
    ends={n:{p for ps in paths for p in ps} for n,paths in routes.items()}
    for e in root.iter():
        if tag(e)=='g' and e.get('class')=='net-label':
            net=e.get('data-net');t=next(x for x in e if tag(x)=='text')
            target=(round(float(t.get('x'))*10),round(float(t.get('y'))*10)+100)
            assert target in ends[net],(file,net,target)
            labels[net].append((*target,'CENTERLEFT'))
        if tag(e)=='text' and e.text in ('GND','GND_F','PWR_RTN','USB_GND'):
            net=e.text
            if net not in ends:continue
            target=(round(float(e.get('x'))*10),round(float(e.get('y'))*10))
            candidates=[p for p in ends[net] if p[0]==target[0] and 0<target[1]-p[1]<=700]
            if candidates:
                p=min(candidates,key=lambda p:abs(target[1]-p[1]));labels[net].append((*p,'CENTERLEFT'))
    return dict(width=round(w*10),height=round(h*10),pins=pins,routes=routes,labels=labels,groups=groups,root=root)


def audit_layouts():
    xml=ET.parse(OLD/'evidence/native/verified_netlist.xml').getroot()
    native={(n.get('ref'),n.get('pin')):net.get('name') for net in xml.findall('./nets/net') for n in net.findall('node')}
    for f in LAYOUTS.glob('*.svg'):
        s=extract_svg(f);expected={k:native[k] for k in s['pins'] if not native[k].startswith('unconnected-')}
        pins={k:p for k,p in s['pins'].items() if k in expected}
        try:
            result=check_geometry(s['routes'],s['labels'],pins,expected)
            print(f.stem,'PASS',len(result['crossings']))
        except AssertionError as e:print(f.stem,str(e)[:1000])

def on(p,a,b):
    return (b[0]-a[0])*(p[1]-a[1])==(b[1]-a[1])*(p[0]-a[0]) and min(a[0],b[0])<=p[0]<=max(a[0],b[0]) and min(a[1],b[1])<=p[1]<=max(a[1],b[1])

def geometry(module,expected,add_labels=False):
    """Resolve drawn segments and explicit labels; reject endpoint/T shorts."""
    routes=module['routes'];labels=module['labels'];pins=module['pins']
    segs=[(n,a,b) for n,paths in routes.items() for ps in paths for a,b in zip(ps,ps[1:]) if a!=b]
    pts={p for _,a,b in segs for p in (a,b)}|{p for k,p in pins.items() if k in expected}
    pts|={(x,y) for ls in labels.values() for x,y,*_ in ls}
    parent={};pn=collections.defaultdict(set)
    def find(x):
        parent.setdefault(x,x)
        if parent[x]!=x:parent[x]=find(parent[x])
        return parent[x]
    def union(a,b):parent[find(a)]=find(b)
    for n,a,b in segs:
        for p in pts:
            if on(p,a,b):pn[p].add(n);union((n,a),(n,p))
    for p,ns in pn.items():assert len(ns)==1,('wire endpoint/T short',module.get('title'),p,ns)
    for k,n in expected.items():assert n in pn[pins[k]],('unwired pin',k,pins[k],n)
    if add_labels:
        islands=collections.defaultdict(list)
        for k,n in expected.items():islands[(n,find((n,pins[k])))].append(pins[k])
        for (n,root),ps in islands.items():
            anchored=any(find((n,(x,y)))==root for x,y,*_ in labels[n])
            if not anchored:
                # Put a real visible net label on each disconnected wire island.
                candidates=[p for p in pts if n in pn[p] and find((n,p))==root]
                p=min(candidates,key=lambda p:(p[1],p[0]))
                labels[n].append((*p,'CENTERLEFT'))
    for n,ls in labels.items():
        for x,y,*_ in ls:
            assert n in pn[(x,y)],('label off wire',n,x,y)
            union((n,(x,y)),('label',n))
    groups=collections.defaultdict(set);target=collections.defaultdict(set)
    for k,n in expected.items():groups[find((n,pins[k]))].add(k);target[n].add(k)
    assert {frozenset(v) for v in groups.values()}=={frozenset(v) for v in target.values()},('drawn islands disconnected',module.get('title'))
    return {'segments':len(segs),'labels':sum(map(len,labels.values())),'pins':len(expected)}


class Builder:
    def __init__(self):
        self.xml=ET.parse(OLD/'evidence/native/verified_netlist.xml').getroot()
        self.native={(n.get('ref'),n.get('pin')):net.get('name') for net in self.xml.findall('./nets/net') for n in net.findall('node')}
        self.netnames={n.rsplit('/',1)[-1]:n for n in self.native.values()}
        with (OLD/'checks/ALL_PART_PROPERTIES_UTF8.csv').open(encoding='utf-8-sig') as f:self.parts={r['Reference']:r for r in csv.DictReader(f)}
        self.cells={};self.instances={};self.tech=None;self.pages=[];self.geometry_reports=[]
        for f in (OLD/'edif').glob('*.edf'):
            tree=read(f.read_text(encoding='ascii'));lib=one(tree,'library')
            self.tech=self.tech or copy.deepcopy(one(lib,'technology'))
            for c in children(lib,'cell'):
                view=one(c,'view')
                if children(view,'contents'):
                    for page in children(one(view,'contents'),'page'):
                        for inst in children(page,'instance'):
                            ref=one(inst,'designator')[1]
                            if ref in self.parts:self.instances[ref]=copy.deepcopy(inst)
                elif identifier(c[1])[2:] in self.parts:self.cells[identifier(c[1])[2:]]=copy.deepcopy(c)
        assert set(self.parts)==set(self.cells)==set(self.instances)
        for fg in children(self.tech,'figureGroup'):
            if children(fg,'textHeight'):one(fg,'textHeight')[1]=str({'TEXT':140,'SMALL':110,'PIN':100,'NETTEXT':100}.get(fg[1],100))

    def module(self,title,w=16000,h=11600):
        return dict(title=title,width=w,height=h,pins={},routes=collections.defaultdict(list),labels=collections.defaultdict(list),components={},notes=[])

    def svg(self,name,title):
        frozen=OUT/'layout_sources'/(name+'.svg')
        file=frozen if frozen.exists() else LAYOUTS/(name+'.svg')
        s=extract_svg(file);s['title']=title;s['components']={};s['notes']=[]
        (OUT/'layout_sources').mkdir(parents=True,exist_ok=True)
        if file.resolve()!=frozen.resolve():shutil.copy2(file,frozen)
        for ref,els in s['groups'].items():
            assert ref in self.parts,ref
            rect=next((e for e in els if tag(e)=='rect' and e.get('class')=='ic'),None)
            box=tuple(round(float(rect.get(k))*10) for k in ('x','y','width','height')) if rect is not None else None
            texts=[]
            if box:
                x,y,w,h=box
                for e in els:
                    if tag(e)=='text' and e.text and e.text not in (ref,self.parts[ref]['Value']):
                        tx,ty=round(float(e.get('x'))*10),round(float(e.get('y'))*10)
                        if x<=tx<=x+w and y<=ty<=y+h:
                            texts.append((e.text,tx,ty,e.get('text-anchor','start')))
            pp={pin:p for (r,pin),p in s['pins'].items() if r==ref}
            if not pp:
                tx=next((e for e in els if tag(e)=='text' and e.text==ref),None)
                assert tx is not None,ref
                center=(round(float(tx.get('x'))*10),round(float(tx.get('y'))*10)+300)
            else:center=(round(sum(p[0] for p in pp.values())/len(pp)),round(sum(p[1] for p in pp.values())/len(pp)))
            center=tuple(round(v/100)*100 for v in center)
            s['components'][ref]=dict(pins=pp,box=box,texts=texts,center=center)
        # SVG metadata is only layout input: authoritative connections come from native XML.
        for e in s['root'].iter():
            if e.get('data-pin'):
                k=tuple(e.get('data-pin').split('.'));n=e.get('data-net')
                assert self.native[k]==n or (n=='NC' and self.native[k].startswith('unconnected-')),(k,n)
        self.connect_local_circuits(s)
        return s

    def connect_local_circuits(self,m):
        """Replace label-only local paths with wires at the relevant circuitry."""
        p=lambda r,n:self.p(m,r,n)
        ina=next((r for r in m['components'] if self.parts[r]['Value']=='INA228AIDGSR'),None)
        if ina:
            shunt=next(r for r in m['components'] if r.startswith('R') and len(m['components'][r]['pins'])==4)
            number=int(ina[1:])
            for i in (0,1):
                r='R'+str(number+i);n=self.n(r,1)
                pin=next(num for num in ('3','4') if self.n(shunt,num)==n)
                start=p(shunt,pin);lane=4200-i*400;yy=3000+i*400
                self.wire(m,n,start,(start[0],yy),(lane,yy),(lane,p(r,1)[1]),p(r,1))
            cap='C'+str(number+2)
            self.wire(m,self.n(ina,6),p(cap,1),(8100,7900),(8400,7900),(8400,6300),p(ina,6))
        if 'U1100' in m['components']:
            self.wire(m,'CTRL_3V3',(7700,1200),(9200,1200),(9200,4750))
            for pin in (1,24,36,48):self.wire(m,'CTRL_3V3',(9200,p('U1100',pin)[1]),p('U1100',pin))
            self.wire(m,self.n('U1100',9),p('R1103',2),(9000,5000),(9000,5450),p('U1100',9))
            self.wire(m,'HSE_IN',p('Y1100',1),(2700,9900),(2700,8650),(9300,8650),(9300,8950),p('U1100',5))
            self.wire(m,'HSE_OUT',p('R1102',1),(5900,9300),(9100,9300),(9100,9650),p('U1100',6))
            self.wire(m,'MCU_NRST',p('U1100',7),(8700,10350),(8700,13400),(4000,13400),p('C1109',1))
            self.wire(m,'MCU_BOOT0',p('U1100',44),(8500,11050),(8500,16800),(1900,16800),p('R1101',1))
            self.wire(m,'SWDIO',p('R1104',1),(16700,4500),(16700,8700),(22500,8700),(22500,10850),p('J1100',2))
            self.wire(m,'SWCLK',p('R1105',1),(16300,6500),(16300,9000),(22900,9000),(22900,12250),p('J1100',4))
        if 'U800' in m['components']:
            self.wire(m,'RAW_5V_F',p('U800',4),(10300,3250),(10300,7750),p('U810',8))
            self.wire(m,'RAW_5V_F',(10300,7750),(10450,7750),(10450,8150),p('U810',5))
            self.wire(m,'RAW_5V_F',(2900,7800),(3500,7800),(3500,7200),(10300,7200))
            self.wire(m,'F_3V3',p('U810',1),(14900,7750),(14900,6200),(8400,6200),(8400,7800),(7600,7800))
        if 'U1300' in m['components']:
            self.wire(m,'CTRL_3V3',(2300,1000),(5500,1000),(5500,7750),p('U1300',5))
            self.wire(m,'CTRL_3V3',(5500,4450),p('U1300',1))
            self.wire(m,'SYS_1V8',(12800,1000),(10100,1000),(10100,4450),p('U1300',8))
        if 'U830' in m['components']:
            for cap,pin,side in [('C831',3,-1),('C833',14,1)]:
                cp=p(cap,1);ip=p('U830',pin);lane=ip[0]+side*600;rail=cp[1]-400
                self.wire(m,self.n('U830',pin),cp,(cp[0],rail),(lane,rail),(lane,ip[1]),ip)

    def passive(self,m,ref,x,y,horizontal=False,length=1200):
        pins=[one(p,'designator')[1] for p in children(one(one(self.cells[ref],'view'),'interface'),'port')]
        assert len(pins)==2,ref
        pp={pins[0]:(x-length//2,y) if horizontal else (x,y-length//2),pins[1]:(x+length//2,y) if horizontal else (x,y+length//2)}
        m['components'][ref]=dict(pins=pp,box=None,texts=[],center=(x,y))
        m['pins'].update({(ref,p):v for p,v in pp.items()})
        return pp

    def ic(self,m,ref,box,left,right,bottom=()):
        x,y,w,h=box;pp={};texts=[]
        for side,items in (('L',left),('R',right),('B',bottom)):
            for numbers,offset in items:
                if not isinstance(numbers,(tuple,list)):numbers=[numbers]
                p=(x-300,y+offset) if side=='L' else (x+w+300,y+offset) if side=='R' else (x+offset,y+h+300)
                end=(x,p[1]) if side=='L' else (x+w,p[1]) if side=='R' else (p[0],y+h)
                for num in numbers:pp[str(num)]=p;m['pins'][(ref,str(num))]=p
                names=[props_edif(next(t for t in children(one(one(self.cells[ref],'view'),'interface'),'port') if one(t,'designator')[1]==str(num)))['PinName'] for num in numbers]
                label=','.join(map(str,numbers))+' '+ '/'.join(dict.fromkeys(names))
                texts.append((label,end[0]+(100 if side=='L' else -100 if side=='R' else 0),end[1]-70,'start' if side=='L' else 'end' if side=='R' else 'middle'))
                n=self.native[(ref,str(numbers[0]))]
                if not n.startswith('unconnected-'):self.wire(m,n,p,end)
        m['components'][ref]=dict(pins=pp,box=box,texts=texts,center=(x+w//2,y+h//2))
        assert set(pp)=={p for r,p in self.native if r==ref},ref

    def p(self,m,r,n):return m['pins'][(r,str(n))]
    def n(self,r,n):return self.native[(r,str(n))]
    def wire(self,m,n,*ps):
        n=self.netnames.get(n,n)
        ps=[p for i,p in enumerate(ps) if i==0 or p!=ps[i-1]]
        if len(ps)>1:m['routes'][n].append(ps)
    def stub(self,m,ref,pin,dx=-500,dy=0):
        p=self.p(m,ref,pin);q=(p[0]+dx,p[1]+dy);n=self.n(ref,pin)
        if n.startswith('unconnected-'):return
        self.wire(m,n,p,q);m['labels'][n].append((*q,'CENTERLEFT'))
    def ground(self,m,ref,pin,dy=400):self.stub(m,ref,pin,0,dy)

    def source(self):
        m=self.module('12 V INPUT / PROTECTION',16000,11600)
        self.ic(m,'J100',(500,1400,1800,1800),[],[(1,400),(2,900),(3,1400)])
        self.ic(m,'U100',(7200,2200,3000,6500),[(1,400),(2,800),(3,2100),(5,3400),(9,4800),(6,5400),(8,5800)],[(15,400),(16,800),(14,1800),(4,2600),(13,3000),(7,3400),(10,3800),(12,4400),(11,5400)],[(17,1500)])
        p=lambda r,n:self.p(m,r,n)
        for ref,x in [('C100',3300),('C104',4500),('D100',5700)]:
            self.passive(m,ref,x,3000);self.wire(m,'VIN_12V_RAW',(x,1800),p(ref,1));self.ground(m,ref,2)
        self.wire(m,'VIN_12V_RAW',p('J100',1),(6600,1800),(6600,3000),p('U100',2))
        self.wire(m,'VIN_12V_RAW',(6600,2600),p('U100',1));self.ground(m,'J100',2)
        for ref,x in [('C102',12200),('C103',14000)]:
            self.passive(m,ref,x,3400);self.wire(m,'VIN_12V_PROT',(x,2600),p(ref,1));self.ground(m,ref,2)
        self.wire(m,'VIN_12V_PROT',p('U100',15),(15200,2600));self.wire(m,'VIN_12V_PROT',p('U100',16),(11000,3000),(11000,2600))
        for ref,y in [('R100',4700),('R101',6300),('R102',7900)]:self.passive(m,ref,4500,y)
        self.wire(m,'VIN_12V_RAW',(6600,1800),(6600,4050),(4500,4050),p('R100',1))
        self.wire(m,self.n('R100',2),p('R100',2),(4500,5500),p('R101',1))
        self.wire(m,self.n('R100',2),(4500,5500),(6200,5500),(6200,4300),p('U100',3))
        self.wire(m,self.n('R101',2),p('R101',2),(4500,7100),p('R102',1))
        self.wire(m,self.n('R101',2),(4500,7100),(6400,7100),(6400,5600),p('U100',5))
        self.ground(m,'R102',2);self.ground(m,'U100',9,250)
        for pin in (6,8,17):self.stub(m,'U100',pin,-400 if pin!=17 else 0,0 if pin!=17 else 400)
        self.passive(m,'C101',11700,7600);self.wire(m,self.n('U100',12),p('U100',12),(11700,6600),p('C101',1));self.ground(m,'C101',2)
        self.passive(m,'R103',13700,8600);self.wire(m,self.n('U100',11),p('U100',11),(13700,7600),p('R103',1));self.ground(m,'R103',2)
        self.passive(m,'R104',14200,5000);self.stub(m,'R104',1,0,-300)
        self.wire(m,'PWR_FLT_N',p('U100',14),(11300,4000),(11300,5900),(14200,5900),p('R104',2))
        m['notes']=['RTN remains separate from GND. NC / SHDN / IMON remain unconnected.']
        return m

    def usb(self):
        m=self.module('USB-C / ESD / ISOLATION / MCU INTERFACE',22000,15000)
        self.ic(m,'J1200',(1200,2000,2600,6500),[],[(['A4','A9','B4','B9'],600),(['A6','B6'],1600),(['A7','B7'],2400),('A5',3300),('B5',4100),('S1',4900),(['A1','A12','B1','B12'],5700),('A8',6100),('B8',6400)])
        self.ic(m,'U1200',(11300,2600,3600,6500),[(1,500),(3,1300),(4,1900),(5,2500),(7,3500),(6,4400),([2,8],5600)],[(16,500),(14,1300),(13,1900),(12,2600),(10,3500),(11,4400),([9,15],5600)])
        p=lambda r,n:self.p(m,r,n)
        self.ic(m,'U1201',(6600,3800,1800,1300),[(1,500),(2,1000)],[],[(3,900)])
        # Two independent USB data paths, including ESD and series resistors.
        for plus,connpin,esdpin,r,uin,y in [(True,'A6',1,'R1202',7,6100),(False,'A7',2,'R1203',6,7000)]:
            self.passive(m,r,9500,y,True)
            n=self.n('J1200',connpin);x=5300 if plus else 5700
            self.wire(m,n,p('J1200',connpin),(x,p('J1200',connpin)[1]),(x,y),p(r,1))
            self.wire(m,n,(x,p('U1201',esdpin)[1]),p('U1201',esdpin))
            self.wire(m,self.n(r,2),p(r,2),p('U1200',uin))
        self.ground(m,'U1201',3)
        for ref,up,x,y in [('R1200','A5',4800,9500),('R1201','B5',6200,10300)]:
            self.passive(m,ref,x,y);n=self.n(ref,1)
            lane=4700 if up=='A5' else 4900
            self.wire(m,n,p('J1200',up),(lane,p('J1200',up)[1]),(lane,y-600),p(ref,1));self.ground(m,ref,2)
        for u,r,x,y in [('U1202','R1200',8000,9500),('U1203','R1201',9000,10300)]:
            self.passive(m,u,x,y);n=self.n(u,1)
            self.wire(m,n,p(r,1),(x,p(r,1)[1]),p(u,1));self.ground(m,u,2)
        self.passive(m,'R1206',3500,10200);self.wire(m,'USB_SHIELD',p('J1200','S1'),(4300,6900),(4300,9200),(3500,9200),p('R1206',1));self.ground(m,'R1206',2)
        self.stub(m,'J1200','A1',300,0)
        # Connector-side and isolated-side supplies remain distinct.
        for ref,x in [('C1205',5000),('U1204',6600),('C1200',8200)]:
            self.passive(m,ref,x,2000);self.wire(m,'USB_VBUS',(x,1100),p(ref,1));self.ground(m,ref,2,300)
        self.wire(m,'USB_VBUS',(5000,1100),(10000,1100),(10000,3100),p('U1200',1))
        self.wire(m,'USB_VBUS',p('J1200','A4'),(4500,2600),(4500,1100),(5000,1100))
        self.passive(m,'C1201',10300,4700);self.wire(m,'USB_3V3_LOCAL',p('U1200',3),(10300,3900),p('C1201',1));self.ground(m,'C1201',2,300)
        for pin in (4,5):self.stub(m,'U1200',pin,-400,0)
        self.stub(m,'U1200',2,-400,0)
        for ref,pin,y in [('R1204',10,6100),('R1205',11,7000)]:
            self.passive(m,ref,17400,y,True);self.wire(m,self.n(ref,1),p('U1200',pin),p(ref,1));self.stub(m,ref,2,2400,0)
        self.passive(m,'R1207',17200,8400);self.wire(m,'USB_ATTACH_3V3',p('U1200',12),(16300,5200),(16300,7600),(17200,7600),p('R1207',1));self.ground(m,'R1207',2)
        for pin in (16,14,13):self.stub(m,'U1200',pin,500,0)
        self.stub(m,'U1200',9,500,0)
        for ref,x in [('C1202',16500),('C1203',18300),('C1204',20100)]:
            self.passive(m,ref,x,3900);self.wire(m,'CTRL_3V3',(x,2800),p(ref,1));self.ground(m,ref,2)
        self.wire(m,'CTRL_3V3',(16500,2800),(20100,2800));m['labels']['CTRL_3V3'].append((16500,2800,'CENTERLEFT'))
        m['notes']=['USB_GND and system GND are separate across ADuM4160.', 'J1200 pin numbers / original footprint metadata preserved.']
        return m

    def vci_family(self,base,measure,title):
        tree=read((ROOT/'R2_CAPTURE_VALUE_004/VCI_COMPLETE.edf').read_text(encoding='ascii'))
        lib=one(tree,'library');cells={identifier(c[1]):c for c in children(lib,'cell')}
        page=one(one(one(cells['VCI_COMPLETE'],'view'),'contents'),'page')
        m=self.module(title,16535,11693)
        m['label_style']='VCI_NETTEXT'
        m['graphics']=[copy.deepcopy(g) for g in children(page,'commentGraphics') if children(g,'figure') and not children(g,'annotate')]
        def remap(ref):
            num=int(re.search(r'\d+',ref)[0]);return re.sub(r'\d+',str(num+(base-540 if num<700 else measure-720)),ref)
        oldpins={};oldrefs={};mapping={}
        for inst in children(page,'instance'):
            oldref=one(inst,'designator')[1];ref=remap(oldref);oldrefs[oldref]=ref
            cell=copy.deepcopy(cells[one(one(inst,'viewRef'),'cellRef')[1]])
            iface=one(one(cell,'view'),'interface');sym=one(iface,'symbol')
            tr=one(inst,'transform');x,ey=map(int,one(one(tr,'origin'),'pt')[1:]);angle=int(one(tr,'orientation')[1][1:])
            pp={}
            for imp in children(sym,'portImplementation'):
                port=next(p for p in children(iface,'port') if identifier(p[1])==imp[1]);num=one(port,'designator')[1]
                px,py=map(int,one(one(one(one(imp,'connectLocation'),'figure'),'dot'),'pt')[1:]);px,py=rotate((px,py),angle)
                oldpins[(oldref,num)]=(x+px,-ey-py);pp[num]=(x+px,-ey-py)
                if ref in self.parts and not(oldref=='U720' and num=='2'):
                    oldnet=self.native[(oldref,num)];newnet=self.native[(ref,num)]
                    assert oldnet not in mapping or mapping[oldnet]==newnet,(oldnet,newnet)
                    mapping[oldnet]=newnet
            if ref not in self.parts:continue
            cell[1]=safe(ref);one(iface,'designator')[1]=type(one(iface,'designator')[1])(ref)
            value=next(p for p in children(iface,'property') if readable(p[1])=='Value');one(value,'string')[1]=type(one(value,'string')[1])(self.parts[ref]['Value'])
            for item in walk_nodes(sym):
                if item[0] in ('display','figure') and isinstance(item[1],str):item[1]='VCI_'+item[1]
            ni=copy.deepcopy(self.instances[ref]);ni[1]=safe(ref);one(one(ni,'viewRef'),'cellRef')[1]=safe(ref)
            trans=one(ni,'transform');trans[:]=copy.deepcopy(tr)
            m['components'][ref]=dict(raw_cell=cell,raw_instance=ni,pins=pp,center=(x,-ey))
            m['pins'].update({(ref,num):p for num,p in pp.items()})
        for net in children(page,'net'):
            oldn=props_edif(net)['SourceNativeNet'];n=mapping[oldn]
            for fig in children(net,'figure'):
                for pat in children(fig,'path'):
                    ps=[(int(p[1]),-int(p[2])) for p in one(pat,'pointList')[1:]]
                    if base!=540 and ps[0]==oldpins[('U720','2')]:continue
                    self.wire(m,n,*ps)
        if base!=540:
            self.stub(m,'U'+str(measure),2,500,0)
        if base==500:
            self.wire(m,self.n('R500',2),oldpins[('R541','1')],oldpins[('R541','2')])
            for ref,x,y,busx,pin in [('R708',13000,8900,15500,4),('R709',14500,9600,15900,5)]:
                self.passive(m,ref,x,y,length=600);self.stub(m,ref,1,0,-250)
                a=self.p(m,ref,2);n=self.n(ref,2);bp=self.p(m,'U700',pin)
                self.wire(m,n,a,(busx,a[1]),(busx,bp[1]),(14800,bp[1]))
        m['notes']=['LDO -> shunt -> DUT; Kelvin wires connect directly to INA228.', 'Values, feedback selection population and INA228 address straps preserved.']
        return m

    def testpoints(self):
        m=self.module('TEST POINTS / NET INDEX',16000,16000)
        for i in range(70):
            ref='TP'+str(1000+i);x=1000+(i//18)*3900;y=1600+(i%18)*720
            pp={'1':(x,y)};m['components'][ref]=dict(pins=pp,box=None,texts=[],center=(x,y));m['pins'][(ref,'1')]=(x,y)
            self.stub(m,ref,1,450,0)
        return m

    def component(self,ref,c,scale):
        """Real editable EDIF cell, original port definitions and instance attributes."""
        if 'raw_cell' in c:
            cell=copy.deepcopy(c['raw_cell']);inst=copy.deepcopy(c['raw_instance'])
            transform_points(one(one(cell,'view'),'interface'),lambda x,y:(scaled(x,scale),-scaled(-y,scale)))
            return cell,inst
        cell=copy.deepcopy(self.cells[ref]);iface=one(one(cell,'view'),'interface');old=one(iface,'symbol');x,y=c['center']
        pp=c['pins'];symbol=['symbol']
        local=lambda p:(scaled(p[0]-x,scale),-scaled(p[1]-y,scale))
        if len(pp)==2:
            ports=children(iface,'port');nums=[one(p,'designator')[1] for p in ports]
            coords=[]
            for num in nums:
                imp=next(i for i in children(old,'portImplementation') if i[1]==safe(num))
                coords.append(tuple(map(float,one(one(one(one(imp,'connectLocation'),'figure'),'dot'),'pt')[1:])))
            a,b=coords;ta,tb=local(pp[nums[0]]),local(pp[nums[1]])
            vx,vy=b[0]-a[0],b[1]-a[1];wx,wy=tb[0]-ta[0],tb[1]-ta[1];den=vx*vx+vy*vy
            real=(vx*wx+vy*wy)/den;imag=(vx*wy-vy*wx)/den
            def xf(px,py):return (round(ta[0]+real*(px-a[0])-imag*(py-a[1])),round(ta[1]+imag*(px-a[0])+real*(py-a[1])))
            for g in walk_nodes(old):
                if g and g[0]=='figure' and any(isinstance(v,list) and v[0]!='dot' for v in g[2:]):
                    new=copy.deepcopy(g);transform_points(new,xf);symbol.append(new)
            horizontal=abs(ta[0]-tb[0])>abs(ta[1]-tb[1])
            labelpos=[(x,y-620),(x,y-380)] if horizontal else [(x+300,y-120),(x+300,y+120)]
            if horizontal and ref.startswith('D'):labelpos=[(x,y+650),(x,y+900)]
            justify='CENTERCENTER' if horizontal else 'CENTERLEFT'
            if not horizontal and ref.startswith('C') and self.parts[ref]['Value'].startswith('1n'):
                labelpos=[(x-300,y-120),(x-300,y+120)];justify='CENTERRIGHT'
        elif len(pp)==4 and ref.startswith('Y'):
            a,b=pp['1'],pp['3'];cx=(a[0]+b[0])//2;cy=(a[1]+b[1])//2
            symbol.append(read(f'(figure GRAPHIC (rectangle {pt(local((cx-250,cy-180)))} {pt(local((cx+250,cy+180)))}))'))
            for side,num in [(-1,'1'),(1,'3')]:
                xx=cx+side*330
                symbol.append(read(path([local((xx,cy-230)),local((xx,cy+230))])))
                symbol.append(read(path([local(pp[num]),local((xx,cy))])))
            for side,num in [(-1,'2'),(1,'4')]:symbol.append(read(path([local(pp[num]),local((cx+side*250,cy+180))])))
            for num,p in pp.items():symbol.append(read(annotation(num,local((p[0]+50,p[1]-80)),'PIN')))
            labelpos=[(cx,cy-750),(cx,cy-500)];justify='CENTERCENTER'
        elif len(pp)==4 and ref.startswith('R'):
            # Four logical Kelvin terminals on one physical two-terminal shunt.
            a,b=pp['1'],pp['2'];mid=(a[1]+b[1])//2;cx=(a[0]+b[0])//2
            zig=[(a[0],mid),(cx-240,mid)]+[(cx-240+i*80,mid+(100 if i%2 else -100)) for i in range(1,6)]+[(cx+240,mid),(b[0],mid)]
            symbol.append(read(path([local(p) for p in zig])))
            for num,end in [('3',a),('4',b)]:symbol.append(read(path([local(pp[num]),local(end)])))
            labelpos=[(cx,mid-400),(cx,mid-180)];justify='CENTERCENTER'
            for num,p in pp.items():symbol.append(read(annotation(num,local((p[0]+60,p[1]-80)),'PIN')))
        else:
            box=c.get('box')
            if not box and len(pp)>1:
                xs=[p[0] for p in pp.values()];ys=[p[1] for p in pp.values()]
                box=(min(xs)+200,min(ys)+200,max(600,max(xs)-min(xs)-400),max(600,max(ys)-min(ys)-400))
                bx,by,bw,bh=box
                for num,p in pp.items():
                    ends=[(bx,max(by,min(by+bh,p[1]))),(bx+bw,max(by,min(by+bh,p[1]))),(max(bx,min(bx+bw,p[0])),by),(max(bx,min(bx+bw,p[0])),by+bh)]
                    end=min(ends,key=lambda q:abs(q[0]-p[0])+abs(q[1]-p[1]))
                    symbol.append(read(path([local(p),local(end)])))
                    symbol.append(read(annotation(num,local((p[0]+50,p[1]-80)),'PIN')))
            if box:
                bx,by,bw,bh=box;symbol.append(read(f'(figure GRAPHIC (rectangle {pt(local((bx,by)))} {pt(local((bx+bw,by+bh)))}))'))
                for text,tx,ty,anchor in c.get('texts',[]):
                    if text.isascii():symbol.append(read(annotation(text,local((tx,ty)), 'PIN',{'start':'CENTERLEFT','end':'CENTERRIGHT','middle':'CENTERCENTER'}[anchor])))
                labelpos=[(bx+bw//2,by+280),(bx+bw//2,by+550)];justify='CENTERCENTER'
            elif len(pp)==1:
                symbol.append(read(f'(figure GRAPHIC (circle {pt(local((x-65,y)))} {pt(local((x+65,y)))}))'))
                labelpos=[(x,y-560),(x,y-330)];justify='CENTERLEFT'
            else:
                symbol.append(read(f'(figure GRAPHIC (rectangle {pt(local((x-260,y-180)))} {pt(local((x+260,y+180)))}))'))
                labelpos=[(x,y-450),(x,y+450)];justify='CENTERCENTER'
        for port in children(iface,'port'):
            num=one(port,'designator')[1];assert num in pp,(ref,num)
            symbol.append(read(f'(portImplementation {identifier(port[1])} (connectLocation (figure GRAPHIC (dot {pt(local(pp[num]))}))))'))
        symbol.append(read(f'(keywordDisplay designator {disp(local(labelpos[0]),"TEXT",justify)})'))
        symbol.append(read(f'(propertyDisplay X_Value {disp(local(labelpos[1]),"TEXT",justify)})'))
        old[:]=symbol
        return cell,copy.deepcopy(self.instances[ref])

    def spread_stacked_pins(self,m):
        for ref,c in m['components'].items():
            groups=collections.defaultdict(list)
            for num,p in c['pins'].items():groups[p].append(num)
            for p,nums in groups.items():
                if len(nums)<2:continue
                nets={self.n(ref,num) for num in nums};assert len(nets)==1,(ref,nums)
                n=next(iter(nets));box=c.get('box')
                bottom=box and p[1]>box[1]+box[3]
                for i,num in enumerate(nums):
                    offset=round((i-(len(nums)-1)/2)*100)
                    q=(p[0]+offset,p[1]) if bottom else (p[0],p[1]+offset)
                    c['pins'][num]=q;m['pins'][(ref,num)]=q;self.wire(m,n,q,p)

    def style(self,name,scale=1):
        key=name if scale==1 else f'S{round(scale*100)}_'+name
        if not any(f[1]==key for f in children(self.tech,'figureGroup')):
            src=next(f for f in children(self.tech,'figureGroup') if f[1]==name)
            f=copy.deepcopy(src);f[1]=key
            if children(f,'textHeight'):one(f,'textHeight')[1]=str(round(float(one(f,'textHeight')[1])*scale))
            self.tech.append(f)
        return key

    def compose(self,name,title,placements,width=23386,height=16535):
        page=['page',safe(name),read(f'(pageSize (rectangle (pt 0 {-height}) (pt {width} 0)))')]
        allpins={};routes=collections.defaultdict(list);labels=collections.defaultdict(list);netdisplay=collections.defaultdict(list);cells=[];instances=[];refs=[];source_modules=[]
        for m,dx,dy,scale in placements:
            self.spread_stacked_pins(m)
            expected={k:self.native[k] for k in m['pins'] if not self.native[k].startswith('unconnected-')}
            report=geometry(m,expected,True);self.geometry_reports.append(dict(Page=name,Module=m['title'],**report))
            convert=lambda p:(dx+scaled(p[0],scale),dy+scaled(p[1],scale))
            for ref,c in m['components'].items():
                assert ref not in refs,ref;refs.append(ref)
                cell,inst=self.component(ref,c,scale)
                for item in walk_nodes(one(one(cell,'view'),'interface')):
                    if item and item[0]=='display':item[1]=self.style(item[1],scale)
                x,y=convert(c['center'])
                tr=one(inst,'transform')
                if 'raw_cell' not in c:tr[:]=read(f'(transform (orientation R0) (origin (pt {x} {-y})))')
                else:one(one(tr,'origin'),'pt')[1:]=[str(x),str(-y)]
                cells.append(cell);instances.append(inst)
                allpins.update({(ref,pin):convert(p) for pin,p in c['pins'].items()})
            for n,paths in m['routes'].items():routes[n]+=[[convert(p) for p in ps] for ps in paths]
            for n,ls in m['labels'].items():
                for x,y,j in ls:
                    px,py=convert((x,y));labels[n].append((px,py,j))
                    style=self.style(m.get('label_style','NETTEXT'),scale)
                    offset=int(one(next(f for f in children(self.tech,'figureGroup') if f[1]==style),'textHeight')[1])
                    netdisplay[n].append(read(disp((px,-py+offset),style,j)))
            page.append(read('(commentGraphics '+annotation(m['title'],(dx+200,-dy-(900 if dy==0 else 300)),self.style('TEXT',scale))+')'))
            for graphic in m.get('graphics',[]):
                g=copy.deepcopy(graphic);transform_points(g,lambda x,y:(dx+scaled(x,scale),-dy-scaled(-y,scale)));page.append(g)
            for i,note in enumerate(m.get('notes',[])):
                page.append(read('(commentGraphics '+annotation(note,(dx+200,-dy-round((m['height']-500+i*220)*scale)),self.style('SMALL',scale))+')'))
            source_modules.append(dict(Title=m['title'],References=list(m['components']),Offset=[dx,dy],Scale=scale))
        expected={k:self.native[k] for k in allpins if not self.native[k].startswith('unconnected-')}
        if name=='P01_INPUT_AUX':
            routes['VIN_12V_PROT'].append([(10736,2568),(11400,2568),(11400,1684),(12512,1684)])
        if name=='P04_VDDI_GROUP':
            routes['VDDI_SRC']+=[[(5680,2450),(5680,1500),(11600,1500),(11600,9854),(15068,9854)],[(11600,2054),(15068,2054)]]
        combined=dict(title=name,pins=allpins,routes=routes,labels=labels)
        geometry(combined,expected)
        page+=instances
        # Explicit NC crosses. No false nets are invented for NC pins.
        for k,p in allpins.items():
            if self.native[k].startswith('unconnected-'):
                x,y=p
                page.append(read('(commentGraphics '+path([(x-40,-y-40),(x+40,-y+40)])+' '+path([(x-40,-y+40),(x+40,-y-40)])+')'))
        for n,paths in routes.items():
            if n not in set(expected.values()):continue
            joined=[read(f'(portRef {safe(pin)} (instanceRef {safe(ref)}))') for (ref,pin),nn in expected.items() if n==nn]
            figs=[read(path([(x,-y) for x,y in ps],'WIRE')) for ps in paths]
            # Only junctions that touch segment endpoints/pins receive dots; plain crossings do not.
            segs=[(a,b) for ps in paths for a,b in zip(ps,ps[1:])]
            pts={p for a,b in segs for p in (a,b)}
            for p in pts:
                directions=set()
                for a,b in segs:
                    if on(p,a,b):
                        for q in (a,b):
                            if q!=p:
                                vx,vy=q[0]-p[0],q[1]-p[1];g=math.gcd(vx,vy);directions.add((vx//g,vy//g))
                if len(directions)>=3:figs.append(read(f'(figure WIRE (dot (pt {p[0]} {-p[1]})))'))
            page.append(['net',['rename',safe(n),['stringDisplay',type(read('("x")')[0])(n.rsplit('/',1)[-1]),*netdisplay[n]]],['joined',*joined],*figs,read(property_('SourceNativeNet',n))])
        page.insert(2,read('(commentGraphics '+annotation(title,(400,-300),'TEXT')+')'))
        top=['cell',safe(name),['cellType','GENERIC'],['view','SCHEMATIC',['viewType','SCHEMATIC'],['interface'],['contents',page]]]
        self.pages.append(dict(name=name,title=title,cell=top,cells=cells,refs=refs,pins=allpins,routes=routes,labels=labels,modules=source_modules,width=width,height=height,placements=placements))
        return top


def walk_nodes(x):
    if isinstance(x,list):
        yield x
        for y in x:yield from walk_nodes(y)

def transform_points(x,xf):
    for n in walk_nodes(x):
        if n and n[0]=='pt':n[1:]=list(map(str,xf(float(n[1]),float(n[2]))))


def build_pages(b):
    vlib=one(read((ROOT/'R2_CAPTURE_VALUE_004/VCI_COMPLETE.edf').read_text(encoding='ascii')),'library')
    for fg in children(one(vlib,'technology'),'figureGroup'):
        f=copy.deepcopy(fg);f[1]='VCI_'+f[1]
        if children(f,'textHeight'):one(f,'textHeight')[1]=str({'VCI_TEXT':100,'VCI_SMALL':90,'VCI_PIN':60,'VCI_NETTEXT':70}.get(f[1],50))
        b.tech.append(f)
    svg=b.svg
    b.compose('P01_INPUT_AUX','01 / 12 V protection + AUX 5 V',[(b.source(),400,800,.68),(svg('test200','AUX 5 V BUCK'),11900,800,.68)])
    b.compose('P02_VBAT_CTRL','02 / VBAT + CTRL 3.3 V',[(svg('test300','VBAT BUCK'),400,800,.68),(svg('test400','CTRL 3.3 V LDO'),11900,800,.68)])
    b.compose('P03_DIG','03 / DIG supply + current measurement',[(b.vci_family(500,700,'DIG / LDO + SHUNT + INA228'),0,0,1)],16535,11693)
    b.compose('P04_VDDI_GROUP','04 / VDDI supply + VDDI / LPDP / OSC measurements',[(b.vci_family(520,710,'VDDI / LDO + SHUNT + INA228'),400,800,.66),(svg('test780','VDDI LPDP'),11900,800,.66),(svg('test790','VDDI OSC'),11900,8600,.66)])
    b.compose('P05_VCI','05 / VCI supply + current measurement',[(b.vci_family(540,720,'VCI / LDO + SHUNT + INA228'),0,0,1)],16535,11693)
    b.compose('P06_IO_SYS','06 / IO 1.2 V + SYS 1.8 V + level translation',[(svg('test600','IO 1.2 V LDO'),400,800,.60),(svg('test620','SYS 1.8 V LDO'),11900,800,.60),(svg('test_level','CONTROL LEVEL TRANSLATION'),400,9600,.60)])
    b.compose('P07_ANALOG','07 / MOSCATO interface + AVDDH measurements',[(svg('test_placeholder','MOSCATO PLACEHOLDER'),400,800,.62),(svg('test730','AVDDH1'),11900,800,.62),(svg('test740','AVDDH2 S/O'),400,8200,.62),(svg('test760','AVDDH2 GM'),11900,8200,.62)])
    b.compose('P08_VGH','08 / VGH1 + VGH2 measurements',[(svg('test750','VGH1'),400,800,.68),(svg('test770','VGH2'),400,8600,.68)],11693,16535)
    b.compose('P09_VGL','09 / Floating power + isolated I2C + VGL1 / VGL2',[(svg('test_floating_power','FLOATING POWER / GND_F'),400,800,.62),(svg('test_isolator','I2C ISOLATION'),11900,800,.62),(svg('test820','VGL1 / POLLING'),400,8300,.62),(svg('test840','VGL2 / POLLING'),11900,8300,.62)])
    b.compose('P10_MCU','10 / MCU + decoupling + clock + reset / SWD + indicators',[(svg('test_mcu','MCU / POWER / CLOCK / DEBUG'),400,800,.55),(svg('test_services','INDICATORS / SERVICE POINTS'),14300,800,.55)])
    b.compose('P11_USB','11 / USB-C + protection + ADuM4160 isolation',[(b.usb(),400,800,1)])
    b.compose('P12_DUT_TEST','12 / DUT connectors + test point index',[(svg('test_headers','DUT CONNECTORS'),400,800,.66),(b.testpoints(),11900,800,.66)])
    refs=[r for p in b.pages for r in p['refs']]
    assert len(refs)==len(set(refs)) and set(refs)==set(b.parts),(set(b.parts)-set(refs))


def edif_tree(b,cells,root,name):
    return ['edif',name,['edifVersion','2','0','0'],['edifLevel','0'],['keywordMap',['keywordLevel','0']],['library','DDI_CONSOLIDATED',['edifLevel','0'],copy.deepcopy(b.tech),*cells],['design',name,['cellRef',root,['libraryRef','DDI_CONSOLIDATED']]]]


def integrate(b):
    net_pages=collections.defaultdict(list)
    for page in b.pages:
        for n in page['routes']:
            if n in {b.native[k] for k in page['pins']}:net_pages[n].append(page['name'])
    shared={n for n,ps in net_pages.items() if len(ps)>1}
    assert all(not n.startswith('/') for n in shared),shared
    cells=[];rootitems=[];rootnets=collections.defaultdict(list);rootfigs=collections.defaultdict(list);rootdisplays=collections.defaultdict(list);ports=[]
    for idx,data in enumerate(b.pages):
        leaf=copy.deepcopy(data['cell']);view=one(leaf,'view');iface=one(view,'interface');page=one(one(view,'contents'),'page')
        nets={props_edif(n)['SourceNativeNet']:n for n in children(page,'net')}
        visible=sorted(shared&set(nets));rows=(len(visible)+1)//2;w=7100;h=max(1500,rows*150+700)
        sym=['symbol',read(f'(figure GRAPHIC (rectangle (pt 0 0) (pt {w} {-h})))'),read(annotation(data['name'],(w//2,-180),'TEXT','CENTERCENTER'))]
        pos=(800+(idx%3)*14800,-1600-(idx//3)*7700)
        iid='BLOCK_'+data['name']
        for i,n in enumerate(visible):
            left=i<rows;j=i if left else i-rows;yy=-650-j*150
            loc=(-200,yy) if left else (w+200,yy);end=(0,yy) if left else (w,yy);pid='H_'+safe(n)
            iface.append(read(f'(port (rename {pid} {quoted(n)}) (direction INOUT))'))
            sym.append(read(f'(portImplementation {pid} (connectLocation (figure GRAPHIC (dot {pt(loc)}))) {path([loc,end])})'))
            x,y,_=data['labels'][n][0]
            page.append(read(f'(portImplementation {pid} (connectLocation (figure GRAPHIC (dot (pt {x} {-y})))))'))
            one(nets[n],'joined').append(['portRef',pid])
            ax,ay=pos[0]+loc[0],pos[1]+loc[1];stub=(ax+(-180 if left else 180),ay)
            rootnets[n].append(['portRef',pid,['instanceRef',iid]])
            rootfigs[n].append(read(path([(ax,ay),stub],'WIRE')))
            rootdisplays[n].append(read(disp((pos[0]+(80 if left else w-80),pos[1]+yy),'SMALL','CENTERLEFT' if left else 'CENTERRIGHT')))
            ports.append(dict(Page=data['name'],Net=n,PortID=pid))
        iface.append(sym);cells+=data['cells']+[leaf]
        rootitems.append(read(f'(instance {iid} (viewRef SCHEMATIC (cellRef {safe(data["name"])})) (transform (origin {pt(pos)})))'))
    for n in sorted(rootnets):rootitems.append(['net',['rename',safe(n),['stringDisplay',read('('+quoted(n)+')')[0],*rootdisplays[n]]],['joined',*rootnets[n]],*rootfigs[n],read(property_('SourceNativeNet',n))])
    rootitems.insert(0,read('(commentGraphics '+annotation('R2 / 12 consolidated functional pages / 12 measurement channels / 379 components',(800,-400),'TEXT')+' '+annotation('Each block opens a connected circuit page. One EDIF import includes all pages.',(800,-700),'TEXT')+')'))
    root=['cell','R2_CONSOLIDATED',['cellType','GENERIC'],['view','SCHEMATIC',['viewType','SCHEMATIC'],['interface'],['contents',['page','ROOT',read('(pageSize (rectangle (pt 0 -33110) (pt 46772 0)))'),*rootitems]]]]
    cells.append(root)
    assert len(cells)==len({identifier(c[1]) for c in cells})
    return edif_tree(b,cells,'R2_CONSOLIDATED','R2_CONSOLIDATED_005'),ports


def verify_emitted_geometry(tree,b):
    lib=one(tree,'library');cells={identifier(c[1]):c for c in children(lib,'cell')};heights={f[1]:int(one(f,'textHeight')[1]) for f in children(one(lib,'technology'),'figureGroup') if children(f,'textHeight')}
    results=[]
    for data in b.pages:
        page=one(one(one(cells[safe(data['name'])],'view'),'contents'),'page')
        pins={};routes=collections.defaultdict(list);labels=collections.defaultdict(list)
        for inst in children(page,'instance'):
            ref=one(inst,'designator')[1];iface=one(one(cells[one(one(inst,'viewRef'),'cellRef')[1]],'view'),'interface');sym=one(iface,'symbol')
            trans=one(inst,'transform');ox,oy=map(int,one(one(trans,'origin'),'pt')[1:]);angle=int(one(trans,'orientation')[1][1:])
            for imp in children(sym,'portImplementation'):
                num=one(next(p for p in children(iface,'port') if identifier(p[1])==imp[1]),'designator')[1]
                px,py=map(int,one(one(one(one(imp,'connectLocation'),'figure'),'dot'),'pt')[1:]);px,py=rotate((px,py),angle)
                pins[(ref,num)]=(ox+px,-oy-py)
        assert pins==data['pins'],('serialized pin positions',data['name'])
        for net in children(page,'net'):
            n=props_edif(net)['SourceNativeNet']
            for f in children(net,'figure'):
                for pat in children(f,'path'):routes[n].append([(int(p[1]),-int(p[2])) for p in one(pat,'pointList')[1:]])
            for d in children(net[1][2],'display'):
                x,y=map(int,one(one(d,'origin'),'pt')[1:]);labels[n].append((x,-y+heights[d[1]],one(d,'justify')[1]))
        m=dict(title=data['name'],pins=pins,routes=routes,labels=labels)
        expected={k:b.native[k] for k in pins if not b.native[k].startswith('unconnected-')}
        results.append(dict(Page=data['name'],**geometry(m,expected)))
    return results


def main():
    OUT.mkdir(exist_ok=True);before={p.relative_to(SOURCE).as_posix():checksum(p) for p in SOURCE.rglob('*') if p.is_file()}
    assert before==json.loads((OLD/'checks/SOURCE_SHA256.json').read_text(encoding='utf-8')), 'Native reference source hash mismatch'
    b=Builder();build_pages(b);tree,ports=integrate(b)
    target=OUT/'R2_ALL_CONSOLIDATED.edf';target.write_text(dump(tree)+'\n',encoding='ascii')
    parsed=read(target.read_text(encoding='ascii'))
    flat,parts,pagecount=flatten(parsed,b.native)
    values=validate_value_displays(parsed)
    for ref,props in parts.items():
        for field in ('Value','Population'):assert props[field]==b.parts[ref][field],(ref,field)
        assert values[ref]==b.parts[ref]['Value']
        orig=props_edif(b.instances[ref])
        for k,v in orig.items():assert props[k]==v,(ref,k)
    assert set(values)==set(b.parts)
    final_cells={identifier(c[1]):c for c in children(one(parsed,'library'),'cell')}
    for ref in b.parts:
        original_ports=children(one(one(b.cells[ref],'view'),'interface'),'port')
        final_ports=children(one(one(final_cells[safe(ref)],'view'),'interface'),'port')
        assert original_ports==final_ports,('port definitions changed',ref)
    reports=verify_emitted_geometry(parsed,b)
    for mutation in ('open','short'):
        bad=copy.deepcopy(parsed);root=next(c for c in children(one(bad,'library'),'cell') if c[1]=='R2_CONSOLIDATED');page=one(one(one(root,'view'),'contents'),'page');nets=children(page,'net')
        ground=next(n for n in nets if props_edif(n)['SourceNativeNet']=='GND')
        if mutation=='open':one(ground,'joined').pop()
        else:one(ground,'joined').append(copy.deepcopy(one(next(n for n in nets if props_edif(n)['SourceNativeNet']!='GND'),'joined')[1]))
        try:flatten(bad,b.native)
        except AssertionError:pass
        else:raise AssertionError('Mutation undetected: '+mutation)
    assert before=={p.relative_to(SOURCE).as_posix():checksum(p) for p in SOURCE.rglob('*') if p.is_file()}
    csvfile(OUT/'checks/FLATTENED_PIN_NETS.csv',flat);csvfile(OUT/'checks/HIERARCHICAL_PORTS.csv',ports)
    csvfile(OUT/'checks/GRAPHICAL_WIRE_CHECK.csv',reports)
    csvfile(OUT/'checks/PAGE_MAP.csv',[dict(Page=p['name'],Title=p['title'],OriginalSheets=';'.join(sorted({b.parts[r]['Sheet'] for r in p['refs']})),Parts=len(p['refs']),Pins=len(p['pins'])) for p in b.pages])
    write_json(OUT/'checks/LAYOUT_MODULES.json',{p['name']:p['modules'] for p in b.pages})
    write_json(OUT/'checks/SOURCE_SHA256.json',before)
    shutil.copy2(OLD/'evidence/native/verified_netlist.xml',OUT/'checks/NATIVE_REFERENCE_NETLIST.xml')
    write_json(OUT/'checks/LAYOUT_INPUT_SHA256.json',{p.name:checksum(p) for p in (OUT/'layout_sources').glob('*.svg')})
    csvfile(OUT/'checks/ALL_PART_PROPERTIES.csv',list(b.parts.values()))
    summary=dict(status='PASS_NATIVE_CONNECTIVITY_AND_DRAWN_WIRES_CAPTURE_IMPORT_PENDING',parts=len(parts),pins=len(b.native),functional_pages=len(b.pages),total_pages=pagecount,previous_total_pages=36,named_nets=len({n for n in b.native.values() if not n.startswith('unconnected-')}),nc_pins=sum(n.startswith('unconnected-') for n in b.native.values()),channels=12,source_files_unchanged=len(before),value_displays=len(values),hierarchical_ports=len(ports),edif_sha256=checksum(target),negative_tests=['disconnected hierarchical port detected','different nets short detected'],limitations=['Actual Capture 17.2 import/DSN netlist/DRC pending','MOSCATO remains original public placeholder','No KiCad electrical or PCB changes'])
    write_json(OUT/'checks/VALIDATION.json',summary)
    (OUT/'reference/converted').mkdir(parents=True,exist_ok=True);(OUT/'reference/qa').mkdir(parents=True,exist_ok=True);(OUT/'edif').mkdir(exist_ok=True)
    for p in b.pages:
        standalone=edif_tree(b,copy.deepcopy(p['cells'])+[copy.deepcopy(p['cell'])],safe(p['name']),p['name'])
        (OUT/'edif'/f'{p["name"]}.edf').write_text(dump(standalone)+'\n',encoding='ascii')
        Renderer(target,safe(p['name'])).render(OUT/'reference/converted'/f'{p["name"]}.svg').save(OUT/'reference/qa'/f'{p["name"]}.png')
    Renderer(target).render(OUT/'reference/converted/ROOT.svg').save(OUT/'reference/qa/ROOT.png')
    make_viewer(b)
    print(json.dumps(summary,indent=2))


def make_viewer(b):
    (OUT/'reference/kicad').mkdir(parents=True,exist_ok=True)
    for f in (OLD/'reference/kicad').glob('*.svg'):shutil.copy2(f,OUT/'reference/kicad'/f.name)
    pages=[]
    for p in b.pages:
        pages.append(dict(name=p['name'],title=p['title'],width=p['width'],height=p['height'],parts=len(p['refs']),pins=len(p['pins']),
          originals=sorted({b.parts[r]['Sheet'] for r in p['refs']}),
          modules=[dict(title=m['title'],box=[dx,dy,scaled(m['width'],s),scaled(m['height'],s)]) for m,dx,dy,s in p['placements']]))
    pages.append(dict(name='ROOT',title='ROOT / 12 functional pages',width=46772,height=33110,parts=379,pins=1035,originals=['DDI_Phase2_2_R2'],modules=[]))
    template=(ROOT/'tools/r2/consolidated_viewer.html').read_text(encoding='utf-8')
    (OUT/'COMPARE.html').write_text(template.replace('__PAGES__',json.dumps(pages)),encoding='utf-8')
    write_json(OUT/'checks/VIEWER_PAGES.json',pages)


def package():
    shutil.copy2(OUT/'README.md',OUT/'README_KO.txt')
    files=sorted(p for p in OUT.rglob('*') if p.is_file() and 'qa' not in p.relative_to(OUT).parts and p.name!='PACKAGE_SHA256.json')
    write_json(OUT/'PACKAGE_SHA256.json',{p.relative_to(OUT).as_posix():checksum(p) for p in files})
    files.append(OUT/'PACKAGE_SHA256.json');dest=ROOT/'R2_Capture17_Consolidated_005.zip'
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
        for p in files:z.write(p,p.relative_to(OUT).as_posix())
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None
        for p in files:assert z.read(p.relative_to(OUT).as_posix())==p.read_bytes()
    print('ZIP verified',dest.name,len(files),'files',dest.stat().st_size,'bytes')


if __name__=='__main__':
    main()
    package()
