"""R013 -> Capture016. Preserve unaffected consolidated layouts; rebuild MCU/control.
Electrical authority is freshly exported KiCad XML, never old EDIF net names.
"""
import collections,copy,csv,json,re,shutil,xml.etree.ElementTree as ET
from types import SimpleNamespace
from build_capture_integrated import read,dump,flatten,props_edif,Quoted as Q
import export_capture_all as ex
from export_capture_all import ROOT,children,one,identifier,safe,quoted,path,annotation,property_,checksum
from build_capture_consolidated import Builder,integrate,edif_tree,transform_points,walk_nodes
from build_input_aux_grid_test import decode
import build_input_aux_grid_test as gridlib
from build_capture_final_008 import page_model,place_powers,DOMAINS
from build_input_aux_power_symbols import power_cell
from build_capture_grid_010 import assert_grid,assert_root_grid
from render_capture_reference import Renderer
from capture_value_display import validate_value_displays
from build_mcu3_012 import RENAMES,DELETED
SRC=ROOT/'R2_REPAIRED_013';OLD=ROOT/'R2_CAPTURE_SRC_014';OUT=ROOT/'R2_CAPTURE_MCU_016'
def js(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def write(p,t):p.write_text(dump(t)+'\n',encoding='ascii',newline='\n')
def rename_tree(t):
 if isinstance(t,list):return [rename_tree(v) for v in t]
 if not isinstance(t,str):return t
 s=t
 for a,b in sorted(RENAMES.items(),key=lambda x:-len(x[0])):s=re.sub(r'(?<![A-Za-z0-9_])'+a+r'(?![A-Za-z0-9_])',b,s)
 return type(t)(s)

def init_builder(native):
 b=Builder.__new__(Builder);b.native=native;b.netnames={n.rsplit('/',1)[-1]:n for n in native.values()};b.cells={};b.instances={};b.parts={};b.tech=None;b.pages=[];b.geometry_reports=[]
 ex.OUT=OUT/'source_symbols';(ex.OUT/'edif').mkdir(parents=True,exist_ok=True)
 for file in sorted(SRC.glob('*.kicad_sch')):
  if file.stem in ('DDI_Phase2_2_R2','PCB_GUIDE'):continue
  # Native component comparison is performed again after hierarchy serialization.
  xml=ET.parse(ROOT/'R2_FIX_REPORTS_013/native_with_guide/verified_netlist.xml').getroot()
  ex.compile_page(file,native,{c.get('ref'):{'value':c.findtext('value')} for c in xml.findall('./components/comp')})
  tree=read((ex.OUT/'edif'/f'{file.stem}.edf').read_text());lib=one(tree,'library');b.tech=b.tech or copy.deepcopy(one(lib,'technology'))
  for c in children(lib,'cell'):
   v=one(c,'view')
   if children(v,'contents'):
    for i in children(one(one(v,'contents'),'page'),'instance'):
     r=one(i,'designator')[1];b.instances[r]=i;b.parts[r]=props_edif(i)
   else:
    iface=one(v,'interface')
    if children(iface,'designator'):b.cells[one(iface,'designator')[1]]=c
 # Comfortable new-page typography; legacy fonts merged separately.
 for f in children(b.tech,'figureGroup'):
  if children(f,'textHeight'):one(f,'textHeight')[1]=str({'TEXT':200,'SMALL':160,'PIN':150,'NETTEXT':160}.get(f[1],100))
 # Canonical two-pin R/C glyphs. Draft-generated native library IDs do not carry
 # KiCad's Device:R identity, so explicitly retain the requested zigzag notation.
 for r,c in b.cells.items():
  if r[0] not in 'RC':continue
  iface=one(one(c,'view'),'interface');sym=one(iface,'symbol');imps=children(sym,'portImplementation')
  if len(imps)!=2:continue
  ports={one(p,'designator')[1]:identifier(p[1]) for p in children(iface,'port')};coords={}
  for imp in imps:coords[imp[1]]=tuple(map(int,one(one(one(one(imp,'connectLocation'),'figure'),'dot'),'pt')[1:]))
  a,bb=coords[ports['1']],coords[ports['2']];mx,my=(a[0]+bb[0])/2,(a[1]+bb[1])/2;vx,vy=bb[0]-a[0],bb[1]-a[1];length=(vx*vx+vy*vy)**.5;ux,uy=vx/length,vy/length
  xy=lambda along,across:(round(mx+ux*along-uy*across),round(my+uy*along+ux*across))
  sym[:]=[v for v in sym if not(isinstance(v,list) and v and v[0]=='figure')]
  for imp in imps:imp[:]=[v for v in imp if not(isinstance(v,list) and v and v[0]=='figure')]
  if r[0]=='R':
   ps=[a,xy(-150,0)]+[xy(-150+i*50,75 if i%2 else -75) for i in range(1,6)]+[xy(150,0),bb];sym.append(read(path(ps)))
  else:
   for ps in [[a,xy(-40,0)],[xy(-40,-160),xy(-40,160)],[xy(40,-160),xy(40,160)],[xy(40,0),bb]]:sym.append(read(path(ps)))
 return b

def stub_all(b,m):
 for (r,p),pt in list(m['pins'].items()):
  if b.n(r,p).startswith('unconnected-'):continue
  # Add labels only at explicitly drawn terminal stubs.
  c=m['components'][r];box=c.get('box');dx,dy=0,400
  if box:dx,dy=(-700,0) if pt[0]<box[0] else (700,0) if pt[0]>box[0]+box[2] else (0,400)
  elif len(c['pins'])==2:
   pp=list(c['pins'].values())
   if pp[0][1]==pp[1][1]:dx,dy=(-400 if pt[0]<c['center'][0] else 400),0
   else:dy=-400 if pt[1]<c['center'][1] else 400
  b.stub(m,r,p,dx,dy)
  if dx<0:m['labels'][b.n(r,p)][-1]=(*m['labels'][b.n(r,p)][-1][:2],'CENTERRIGHT')

def add_small(b,m,r,x,y,h=False):
 ps=[p for rr,p in b.native if rr==r]
 if len(ps)==2:b.passive(m,r,x,y,h,800)
 else:
  pp={p:(x,y) for p in ps};m['components'][r]=dict(pins=pp,box=None,texts=[],center=(x,y));m['pins'].update({(r,p):v for p,v in pp.items()})

def new_mcu(b,refs):
 m=b.module('STM32G0B1CBT6 / GP LQFP48 / 3 independent I2C buses',44000,31000)
 left=[4,6,31,5,7,30,8,9,10,35,36,12,13,14,15,16,19,20,48,38,39,40,41,44]
 right=[p for p in range(1,49) if p not in left]
 b.ic(m,'U1100',(17000,2500,7000,21000),[(p,1000+i*800) for i,p in enumerate(left)],[(p,1000+i*800) for i,p in enumerate(right)])
 # Supply bank and VREF network, tied by actual local wires.
 for i,r in enumerate(['C1100','C1101','C1102','C1103','C1104','C1110']):add_small(b,m,r,2000+i*2200,4000)
 for r,x in [('R1103',3000),('C1105',6000),('C1106',9000)]:add_small(b,m,r,x,7000,r=='R1103')
 add_small(b,m,'R1100',3000,10200);add_small(b,m,'C1109',6000,12000);add_small(b,m,'SW1100',9000,12000)
 b.ic(m,'Y1100',(4500,15300,3400,1800),[(1,900)],[(3,900)],[(2,1000),(4,2400)])
 add_small(b,m,'C1107',3000,18800);add_small(b,m,'C1108',10000,18800);add_small(b,m,'R1102',11000,16200,True)
 b.ic(m,'J1100',(4000,23000,4500,6000),[(p,1000+i*1000) for i,p in enumerate([1,3,5,7,9])],[(p,1000+i*1000) for i,p in enumerate([2,4,6,8,10])])
 add_small(b,m,'R1104',12000,24000,True);add_small(b,m,'R1105',12000,25000,True)
 for i in range(3):
  add_small(b,m,'R'+str(1500+i),30000+i*4000,5000);add_small(b,m,'D'+str(1500+i),30000+i*4000,7500)
 for i,r in enumerate(sorted(refs-set(m['components']))):add_small(b,m,r,29500+(i%3)*4500,11500+(i//3)*3000)
 stub_all(b,m)
 p=lambda r,n:b.p(m,r,n)
 for n,rs in [('CTRL_3V3',['C1100','C1101','C1102','C1103','C1104','C1110'])]:
  b.wire(m,n,(2000,3200),(13000,3200))
  for r in rs:b.wire(m,n,p(r,1),(p(r,1)[0],3200))
 # VREF and reset local branches.
 b.wire(m,'MCU_VREF',p('R1103',2),(10500,7000))
 for r in ['C1105','C1106']:b.wire(m,'MCU_VREF',p(r,1),(p(r,1)[0],6200),(10500,6200),(10500,7000))
 b.wire(m,'MCU_NRST',p('R1100',2),(3000,11200),(9000,11200))
 for r in ['C1109','SW1100']:b.wire(m,'MCU_NRST',p(r,1),(p(r,1)[0],11200))
 b.wire(m,'HSE_IN',p('Y1100',1),(3000,16200),p('C1107',1))
 b.wire(m,'HSE_XTAL_OUT',p('Y1100',3),p('R1102',2))
 # R1102 pins point left/right; pin1 HSE_OUT cannot cross pin2.
 # Reorient resistor so crystal side is left; swap its geometry only.
 c=m['components']['R1102'];c['pins']['1'],c['pins']['2']=c['pins']['2'],c['pins']['1'];m['pins']['R1102','1'],m['pins']['R1102','2']=c['pins']['1'],c['pins']['2']
 # Replace HSE routes around this resistor after its orientation change.
 for short in ['HSE_OUT','HSE_XTAL_OUT']:
  n=b.netnames[short];m['routes'][n]=[];m['labels'][n]=[]
 b.wire(m,'HSE_XTAL_OUT',p('Y1100',3),p('R1102',2));b.wire(m,'HSE_XTAL_OUT',(10000,16200),p('C1108',1))
 for r,pn in [('U1100',9),('R1102',1)]:b.stub(m,r,pn,-700 if r=='U1100' else 700,0)
 for i in range(3):
  r='R'+str(1500+i);d='D'+str(1500+i);b.wire(m,b.n(r,2),p(r,2),(p(r,2)[0]+1400,p(r,2)[1]),(p(r,2)[0]+1400,p(d,2)[1]),p(d,2))
 for rr,pinno in [('R1104',2),('R1105',4)]:
  b.wire(m,b.n(rr,1),p('J1100',pinno),p(rr,1))
 m['notes']=['MCU reset remains; DDI RESET removed. No external BOOT0 header. SWD / option-byte Flash boot.', 'C1100/4 at pin6; C1101/1110 at pin31; C1103 at VBAT; C1105/6 at VREF+. Placement matters.','Signals sharing an exact net label are connected. Firmware migration and timing validation required.']
 assert set(m['components'])==refs,(set(m['components'])^refs)
 return m

def new_i2c(b):
 m=b.module('MOSCATO I2C2 / 3.3 V to 1.8 V / mutually exclusive jumper selection',28000,15000)
 b.ic(m,'U1310',(6000,4000,5000,6500),[(1,1500),(8,2800),(7,4200),(2,5500)],[(4,1500),(5,2800),(3,4200),(6,5500)])
 for r,x,y in [('R1310',2000,3500),('R1311',4000,3500),('C1310',3000,10000),('C1311',12500,9500),('R1312',20500,10000),('R1313',24500,10000)]:add_small(b,m,r,x,y)
 for r,x,y in [('J1310',16000,4000),('J1311',16000,10000),('J1312',23000,4000)]:b.ic(m,r,(x,y,2400,3600),[(1,1000),(2,2000),(3,3000)],[])
 add_small(b,m,'TP1310',13500,11000);add_small(b,m,'TP1311',13500,13000)
 stub_all(b,m);p=lambda r,n:b.p(m,r,n)
 for r,ip in [('R1310',1),('R1311',8)]:b.wire(m,b.n(r,2),p(r,2),(p(r,2)[0],p('U1310',ip)[1]),p('U1310',ip))
 for ip,hp in [(4,1),(5,3)]:b.wire(m,b.n('U1310',ip),p('U1310',ip),(14500,p('U1310',ip)[1]),(14500,p('J1310',hp)[1]),p('J1310',hp))
 for r,hp in [('TP1310',1),('TP1311',3)]:b.wire(m,b.n(r,1),p(r,1),p('J1311',hp))
 # One visible label per already-wired local island avoids overprinting parts.
 for r,pn,keep in [('U1310',1,0),('U1310',8,0),('J1310',1,0),('J1310',3,0),('TP1310',1,-1),('TP1311',1,-1)]:
  n=b.n(r,pn);ls=m['labels'][n];m['labels'][n]=[ls[keep]]
 m['notes']=['J1312 -> J1310 (MCU) OR J1311 (external). SDA / GND / SCL. NEVER join both masters.', 'No power pin. External controller must use 1.8 V. MOSCATO must be powered from SYS_1V8.', '1 MHz is a target: measure rise/fall with actual jumpers; account for adapter and internal10k pullups.']
 return m

def patch_existing(tree,native,b,name):
 tree=rename_tree(tree);d=decode(tree);lib,cells,page,pins,local,origins,routes,labels,heights=d
 # Remove old reset parts and their cell definitions; no original source files edited.
 for i in list(children(page,'instance')):
  if one(i,'designator')[1] in DELETED:page.remove(i)
 for c in list(children(lib,'cell')):
  if identifier(c[1]) in {safe(r) for r in DELETED}:lib.remove(c)
 for net in list(children(page,'net')):
  n=props_edif(net)['SourceNativeNet'];j=one(net,'joined')
  j[1:]=[p for p in j[1:] if not children(p,'instanceRef') or one(p,'instanceRef')[1] not in {safe(r) for r in DELETED}]
  if 'DDI_RESET' in n or n=='MCU_BOOT0' or len(j)==1:page.remove(net)
  else:
   targets=set()
   for pr in j[1:]:
    if not children(pr,'instanceRef'):continue
    iid=one(pr,'instanceRef')[1];inst=next(i for i in children(page,'instance') if identifier(i[1])==iid);rr=one(inst,'designator')[1]
    cc=cells[one(one(inst,'viewRef'),'cellRef')[1]];port=next(p for p in children(one(one(cc,'view'),'interface'),'port') if identifier(p[1])==pr[1]);pn=one(port,'designator')[1]
    if (rr,pn) in native:targets.add(native[rr,pn])
   if targets:
    assert len(targets)==1,(name,n,targets)
    new=next(iter(targets));net[1][1]=safe(new);net[1][2][1]=Q(new.rsplit('/',1)[-1]);one(next(p for p in children(net,'property') if ex.readable(p[1])=='SourceNativeNet'),'string')[1]=Q(new)
 # Native part properties are authoritative, while old geometry remains intact.
 for i in children(page,'instance'):
  ref=one(i,'designator')[1]
  if ref not in b.instances:continue
  c=cells[one(one(i,'viewRef'),'cellRef')[1]];iface=one(one(c,'view'),'interface')
  i[:]=[v for v in i if not(isinstance(v,list) and v and v[0]=='property')]+copy.deepcopy(children(b.instances[ref],'property'))
  for p in children(iface,'property'):
   if ex.readable(p[1])=='Value':one(p,'string')[1]=Q(b.parts[ref]['Value'])
  fresh=one(one(b.cells[ref],'view'),'interface')
  for port in children(iface,'port'):
   pn=one(port,'designator')[1];newp=next(p for p in children(fresh,'port') if one(p,'designator')[1]==pn)
   port[:]=[v for v in port if not(isinstance(v,list) and v and v[0]=='property')]+copy.deepcopy(children(newp,'property'))
 # Changed U1300 pin3 now GND, pin6 NC; J1400 pin11 NC.
 for r,pnum in [('U1300','3'),('U1300','6'),('J1400','11')]:
  if (r,pnum) not in pins:continue
  x,y=pins[r,pnum];new=native[r,pnum]
  if new.startswith('unconnected-'):
   page.append(read('(commentGraphics '+path([(x-100,y-100),(x+100,y+100)])+' '+path([(x-100,y+100),(x+100,y-100)])+')'))
  else:
   n=next(n for n in children(page,'net') if props_edif(n)['SourceNativeNet']==new);one(n,'joined').append(read(f'(portRef {safe(pnum)} (instanceRef {safe(r)}))'))
   end=(x-1000,y);n.append(read(path([(x,y),end],'WIRE')));style='NETTEXT';height=heights[style];n[1][2].append(read(ex.disp((end[0],end[1]+height),style,'CENTERRIGHT')))
  # The old drawing put the pin shaft in the removed net: restore it as a
  # symbol primitive for both the newly grounded and newly NC physical pins.
  inst=next(i for i in children(page,'instance') if one(i,'designator')[1]==r);iface=one(one(cells[one(one(inst,'viewRef'),'cellRef')[1]],'view'),'interface');sym=one(iface,'symbol');imp=next(p for p in children(sym,'portImplementation') if p[1]==safe(pnum));px,py=local[r,pnum];rect=next(rr for f in children(sym,'figure') for rr in children(f,'rectangle'));xs=[int(p[1]) for p in children(rect,'pt')];ys=[int(p[2]) for p in children(rect,'pt')];bx=min(xs) if px<min(xs) else max(xs);imp.append(read(path([(px,py),(bx,py)])))
  if new=='GND':
   vref='PWR_P06_IO_SYS_GND_R012';page.append(read(f'(instance {vref} (viewRef NORMAL (cellRef R2_POWER_GND)) (transform (orientation R270) (origin (pt {end[0]} {end[1]}))) (designator "{vref}") (property (rename X_Value "Value") (string "GND")) (property Population (string "VIRTUAL_POWER_SYMBOL")))'));one(n,'joined').append(read(f'(portRef P (instanceRef {vref}))'));n[1][2].pop()
 # Add two logical MOSCATO ports outside old placeholder right edge.
 if ('U900','1') in pins:
  r='U900';inst=next(i for i in children(page,'instance') if one(i,'designator')[1]==r);c=cells[one(one(inst,'viewRef'),'cellRef')[1]];iface=one(one(c,'view'),'interface');sym=one(iface,'symbol');ox,oy=origins[r]
  rect=one(one(sym,'figure'),'rectangle');xs=[int(p[1]) for p in children(rect,'pt')];ys=[int(p[2]) for p in children(rect,'pt')];xx=max(xs);yy=min(ys)
  # Bottom pins on 100mil grid, outside the existing body and its other pins.
  for idx,pnum in enumerate(['SDA','SCL']):
   px=round((min(xs)+(idx+1)*(max(xs)-min(xs))/3)/100)*100;py=yy-600
   fresh=one(one(b.cells[r],'view'),'interface');port=next(p for p in children(fresh,'port') if one(p,'designator')[1]==pnum);iface.append(copy.deepcopy(port))
   sym.append(read(f'(portImplementation {safe(pnum)} (connectLocation (figure GRAPHIC (dot (pt {px} {py})))) '+path([(px,yy),(px,py)])+')'))
   sym.append(read(annotation(pnum,(px,yy+150),'PIN','CENTERCENTER')))
   x,y=ox+px,oy+py;n=native[r,pnum];end=(x,y-700)
   justify='CENTERRIGHT' if idx==0 else 'CENTERLEFT'
   page.append(read(f'(net (rename {safe(n)} (stringDisplay {quoted(n)} {ex.disp((end[0],end[1]+heights["NETTEXT"]),"NETTEXT",justify)})) (joined (portRef {safe(pnum)} (instanceRef {safe(r)}))) '+path([(x,y),end],'WIRE')+' '+property_('SourceNativeNet',n)+')'))
 if name=='P12_DUT_TEST':
  for node in walk_nodes(tree):
   if node and node[0]=='stringDisplay' and 'DDI_RESET' in str(node[1]):node[1]=Q(str(node[1]).replace('DDI_RESET_1V8','RESERVED_NC').replace('DDI_RESET','RESERVED_NC'))
 return tree

def finish_new_page(b,m,name,title):
 for c in m['components'].values():c['center']=tuple(round(v/100)*100 for v in c['center'])
 b.compose(name,title,[(m,0,0,1)],m['width'],m['height']);data=b.pages.pop();tree=edif_tree(b,data['cells']+[data['cell']],safe(name),name)
 lib=one(tree,'library');tp=one(lib,'technology');tp.append(read('(figureGroup POWER_TEXT (pathWidth 0) (textHeight 160))'))
 for n in DOMAINS:lib.insert(-1,power_cell(n))
 # Draw visible symbol shafts for NC pins as well as connected pins.
 for c in children(lib,'cell'):
  v=one(c,'view')
  if children(v,'contents'):continue
  iface=one(v,'interface')
  if not children(iface,'designator'):continue
  r=one(iface,'designator')[1];co=m['components'].get(r)
  if not co or not co.get('box'):continue
  x,y=co['center'];bx,by,bw,bh=co['box'];sym=one(iface,'symbol')
  for imp in children(sym,'portImplementation'):
   pnum=one(next(p for p in children(iface,'port') if identifier(p[1])==imp[1]),'designator')[1];px,py=co['pins'][pnum]
   end=(bx,py) if px<bx else (bx+bw,py) if px>bx+bw else (px,by+bh)
   imp.append(read(path([(px-x,-py+y),(end[0]-x,-end[1]+y)])))
 place_powers(tree,[],lambda x,y:(x,y),name)
 return tree

def main():
 gridlib.GRID=100
 for d in ['edif','checks','reference/before','reference/after','reference/qa']:(OUT/d).mkdir(parents=True,exist_ok=True)
 x=ET.parse(ROOT/'R2_FIX_REPORTS_013/native_with_guide/verified_netlist.xml').getroot();native={(n.get('ref'),n.get('pin')):net.get('name') for net in x.findall('./nets/net') for n in net.findall('node')};b=init_builder(native)
 parts={c.get('ref') for c in x.findall('./components/comp')};pages=[];virtual={};reports=[];tech=None
 for file in sorted((OLD/'edif').glob('*.edf')):
  name=file.stem;old=read(file.read_text());oldrefs={one(i,'designator')[1] for i in children(decode(old)[2],'instance')};refs=(oldrefs&parts)-DELETED
  if name=='P10_MCU':tree=finish_new_page(b,new_mcu(b,refs|{'C1110'}),name,'10 / MCU + supplies + clock + reset + SWD + service')
  else:tree=patch_existing(old,native,b,name)
  for node in walk_nodes(tree):
   if node and node[0]=='stringDisplay':
    node[1]=Q(str(node[1]).replace('R010: DIG 5 ohm','R013: DIG 1.248 V / 5 ohm').replace('R011: VCI SRC','R013: VCI 3.01496 V SRC').replace('04 / VDDI','04 / VDDI 1.81008 V'))
  pages.append((name,tree));shutil.copyfile(OLD/'reference/after'/f'{name}.svg',OUT/'reference/before'/f'{name}.svg')
 pages.append(('P13_MOSCATO_I2C',finish_new_page(b,new_i2c(b),'P13_MOSCATO_I2C','13 / MOSCATO 1.8 V I2C master selection')))
 bp=[];tech=copy.deepcopy(one(one(read((OLD/'R2_ALL_SRC_014.edf').read_text()),'library'),'technology'))
 # Rename new page styles to avoid changing typography on any preserved page.
 for name,t in pages:
  if name in ['P10_MCU','P13_MOSCATO_I2C']:
   styles={f[1] for f in children(one(one(t,'library'),'technology'),'figureGroup')}
   for node in walk_nodes(t):
    if node and node[0] in ['figureGroup','figure','display'] and len(node)>1 and isinstance(node[1],str) and node[1] in styles:node[1]='NEW_'+node[1]
   for fg in children(one(one(t,'library'),'technology'),'figureGroup'):
    if fg[1] not in {f[1] for f in children(tech,'figureGroup')}:tech.append(copy.deepcopy(fg))
  physical={k:native[k] for k in decode(t)[3] if k in native};d,vn,labs,check=page_model(t,name,physical);virtual.update(vn);assert_grid(t)
  flatten(t,{**physical,**vn});write(OUT/'edif'/f'{name}.edf',t)
  top=copy.deepcopy(d[1][one(one(t,'design'),'cellRef')[1]]);iface=one(one(top,'view'),'interface');iface[:]=['interface'];pg=one(one(one(top,'view'),'contents'),'page')
  for imp in list(children(pg,'portImplementation')):pg.remove(imp)
  for n in children(pg,'net'):one(n,'joined')[1:]=[p for p in one(n,'joined')[1:] if children(p,'instanceRef')]
  cells=[copy.deepcopy(c) for cid,c in d[1].items() if not cid.startswith('R2_POWER_') and not children(one(c,'view'),'contents')]
  bp.append(dict(name=name,title=name,cell=top,cells=cells,pins={k:(x,-y) for k,(x,y) in d[3].items()},routes={n:[[(x,-y) for x,y in ps] for ps in rs] for n,rs in d[6].items()},labels={n:[(x,-y,j) for x,y,j in ls] for n,ls in labs.items()},refs=sorted({r for r,p in physical})))
  reports.append(dict(Page=name,Geometry=check,Parts=len({r for r,p in physical}),Pins=len(physical)))
 bp[0]['cells'] += [power_cell(n) for n in sorted(DOMAINS)]
 # Bind preserved power symbols to their original font; all library cells unique.
 tech.append(read('(figureGroup R016_ROOT (pathWidth 0) (textHeight 200))'))
 full,ports=integrate(SimpleNamespace(pages=bp,tech=tech,native={**native,**virtual}))
 full[1]='R2_MCU_016';one(full,'design')[1]='R2_MCU_016'
 # Scale only hierarchy symbols/root so the generated 50mil rows become100mil.
 lib=one(full,'library');root=next(c for c in children(lib,'cell') if c[1]=='R2_CONSOLIDATED');rootpg=one(one(one(root,'view'),'contents'),'page')
 for c in children(lib,'cell'):
  if identifier(c[1]) in {safe(p['name']) for p in bp}:transform_points(one(one(one(c,'view'),'interface'),'symbol'),lambda x,y:(int(2*x),int(2*y)))
 transform_points(rootpg,lambda x,y:(int(2*x),int(2*y)))
 # Root stubs were180mil: snap free ends to200mil before 2x scale; labels at wire ends.
 for net in children(rootpg,'net'):
  net[1][2][:]=net[1][2][:2]
  for fig in children(net,'figure'):
   for pa in children(fig,'path'):
    pts=one(pa,'pointList');end=pts[-1];end[1]=str(round(int(end[1])/100)*100);xx,yy=map(int,end[1:]);net[1][2].append(read(ex.disp((xx,yy+200),'R016_ROOT','CENTERLEFT')))
 for node in walk_nodes(rootpg):
  if node and node[0]=='stringDisplay' and '379 components' in str(node[1]):node[1]=Q('R013 / 13 functional pages / 12 measurement channels / 385 physical parts')
 target=OUT/'R2_ALL_MCU_016.edf';write(target,full);full=read(target.read_text());flat,props,count=flatten(full,{**native,**virtual});assert count==14 and set(props)-set(r for r,p in virtual)==parts
 assert_root_grid(full)
 for name,t in pages:
  sub=copy.deepcopy(full);one(one(sub,'design'),'cellRef')[1]=safe(name);physical={k:native[k] for k in decode(sub)[3] if k in native};page_model(sub,name,physical);assert_grid(sub)
  Renderer(target,safe(name)).render(OUT/'reference/after'/f'{name}.svg').save(OUT/'reference/qa'/f'{name}.png')
 Renderer(target).render(OUT/'reference/after/ROOT.svg').save(OUT/'reference/qa/ROOT.png');shutil.copyfile(OLD/'reference/after/ROOT.svg',OUT/'reference/before/ROOT.svg')
 clean=copy.deepcopy(full)
 for c in children(one(clean,'library'),'cell'):
  for co in children(one(c,'view'),'contents'):
   for pg in children(co,'page'):
    for i in list(children(pg,'instance')):
     if children(i,'designator') and one(i,'designator')[1] not in parts:pg.remove(i)
 values=validate_value_displays(clean);assert set(values)==parts
 for r in parts:
  for k,v in b.parts[r].items():assert props[r][k]==v,(r,k,props[r].get(k),v)
 ex.csvfile(OUT/'checks/PHYSICAL_PIN_NETS.csv',[r for r in flat if r['Reference'] in parts]);js(OUT/'checks/PAGE_VALIDATION.json',reports);js(OUT/'checks/VIEWER_PAGES.json',[dict(name='ROOT')]+[dict(name=n) for n,t in pages]);shutil.copyfile(ROOT/'R2_FIX_REPORTS_013/native_with_guide/verified_netlist.xml',OUT/'checks/NATIVE_REFERENCE_NETLIST.xml')
 js(OUT/'checks/VALIDATION.json',dict(status='PASS_STATIC_CAPTURE_IMPORT_PENDING_HARDWARE_HOLD',parts=len(parts),pins=len(native),pages=count,grid_mil=100,channels=12,ddi_reset_removed=True,original_layouts_preserved_except_MCU=True,nc_pins=sum(n.startswith('unconnected-') for n in native.values()),power_symbols=len(virtual),edif_sha256=checksum(target)))
 print('CAPTURE016 PASS',len(parts),len(native),count,flush=True)
if __name__=='__main__':main()
