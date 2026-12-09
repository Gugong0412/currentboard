"""Deterministic 100mil KiCad page drafting helpers for R012 changed pages."""
import copy,json,math,uuid,re
from build_capture_integrated import read,dump,Quoted as Q
from export_b5_vci_edif import children,one,props
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'currentboard/R012/drawing/'+s))
def quote(x):return json.dumps(str(x),ensure_ascii=False)
def render_sheet(out,name,original,components,rootid,sheetid):
 def r(s):return read(s)
 tree=r(f'(kicad_sch (version 20231120) (generator "ddi_r012") (uuid {uid(name)}) (paper "A2") (title_block (title {quote(name+" / R012 G0B1 and MOSCATO control")}) (rev "R2-012") (company "DDI Current Measurement Board")))')
 libs=['lib_symbols'];tree.append(libs)
 def text(s,x,y,size=1.27):tree.append(r(f'(text {quote(s)} (at {x} {y} 0) (effects (font (size {size} {size})) (justify left)) (uuid {uid(name+s)}))'))
 text(name+' / R012',15.24,17.78,2.032)
 text('Review draft. Net labels are electrical connections. 12 measurement channels unchanged.',15.24,25.4)
 if name=='B13_I2C':
  text('J1312 target -> jumper to J1310 MCU OR J1311 external. Never connect both. SDA/GND/SCL; no power pin.',15.24,33.02)
  text('External adapter: 1.8V only. 1MHz target requires pullup/cable capacitance validation; powered target only.',15.24,40.64)
 if name=='B11_CORE':text('GP STM32G0B1CBT6, NOT N suffix. I2C1=INA / I2C2=MOSCATO / I2C3=VGL. PD0..PD3 spare NC.',15.24,33.02)
 if name=='B11_DEBUG':text('SWD retained. PA14 is SWCLK/BOOT0. No BOOT header; Flash boot option-byte provisioning required.',15.24,33.02)
 if name=='B9':text('MOSCATO is a functional placeholder. SDA/SCL are logical port IDs, not physical IC pad numbers.',15.24,33.02)
 if name=='B13':text('DDI RESET removed. U1300 unused A2=GND, B2=NC. Only MOSCATO EN is translated.',15.24,33.02)
 # Retrieve canonical existing small-symbol graphics and footprint bindings.
 oldlibs={};oldinst={}
 for f in out.glob('*.kicad_sch'):
  if f.stem==name and original is None:continue
  t=read(f.read_text(encoding='utf-8'))
  for s in children(t,'symbol'):oldinst[props(s)['Reference']]=s
  for ls in children(t,'lib_symbols'):
   for s in children(ls,'symbol'):oldlibs[str(s[1])]=s
 big=[c for c in components if len(c['pins'])>2];small=[c for c in components if c not in big]
 positions={};col=0;y=76.2;maxbottom=60
 for c in big:
  rows=math.ceil(len(c['pins'])/2);height=max(25.4,(rows+2)*5.08);x=101.6+col*185.42
  positions[c['ref']]=(x,y+height/2,rows);maxbottom=max(maxbottom,y+height+20.32)
  col+=1
  if col==3:col=0;y=maxbottom+10.16
 smalltop=math.ceil(maxbottom/2.54)*2.54+20.32 if big else 76.2
 for i,c in enumerate(small):positions[c['ref']]=(50.8+(i%6)*88.9,smalltop+(i//6)*55.88,0)
 for c in big+small:
  ref=c['ref'];x,y,rows=positions[ref];x=round(x/2.54)*2.54;y=round(y/2.54)*2.54
  originalinst=oldinst.get(ref);short=ref+'_R012';lid='DDI_Project:'+short
  graphicinst=originalinst
  if ref in ['C1110','C1310','C1311','R1310','R1311','R1312','R1313']:graphicinst=oldinst['C1100' if ref[0]=='C' else 'R1300']
  if graphicinst is None and len(c['pins'])==2 and ref[0] in 'RC':graphicinst=oldinst['C1100' if ref[0]=='C' else 'R1300']
  useold=graphicinst is not None and len(c['pins'])<=2
  points={}
  if useold:
   oldlid=str(one(graphicinst,'lib_id')[1]);lib=copy.deepcopy(oldlibs[oldlid]);oldshort=oldlid.split(':')[-1];lib[1]=Q(lid)
   for sub in children(lib,'symbol'):
    sub[1]=Q(str(sub[1]).replace(oldshort,short))
    for p in children(sub,'pin'):
     a=one(p,'at');points[str(one(p,'number')[1])]=(float(a[1]),float(a[2]),int(a[3]))
  else:
   height=max(10.16,(rows+1)*5.08);half=height/2;half=math.ceil(half/2.54)*2.54
   lib=r(f'(symbol {quote(lid)} (pin_names (offset 1.016)) (in_bom yes) (on_board yes) (property "Reference" "U" (at 0 0 0) (effects (font (size 1.27 1.27)))) (property "Value" {quote(c["Value"])} (at 0 0 0) (effects (font (size 1.27 1.27)))) (symbol {quote(short+"_0_1")} (rectangle (start -30.48 {half}) (end 30.48 {-half}) (stroke (width 0.254) (type default)) (fill (type background)))) (symbol {quote(short+"_1_1")}))')
   unit=children(lib,'symbol')[-1]
   for i,p in enumerate(c['pins']):
    left=i<rows;j=i if left else i-rows;px=-35.56 if left else 35.56;py=half-5.08-j*5.08;angle=0 if left else 180
    points[p['number']]=(px,py,angle)
    unit.append(r(f'(pin {p["type"]} line (at {px} {py} {angle}) (length 5.08) (name {quote(p["name"])} (effects (font (size 1.016 1.016)))) (number {quote(p["number"])} (effects (font (size 1.016 1.016)))))'))
  libs.append(lib)
  fp=props(originalinst).get('Footprint','') if originalinst else ''
  if ref=='U1100':fp='DDI_Verified:LQFP-48_7x7mm_P0.5mm'
  if ref=='U1310':fp='DDI_Verified:VSSOP-8_2.3x2mm_P0.5mm'
  if ref.startswith('J131'):fp='DDI_Verified:PinHeader_1x03_P2.54mm_Vertical'
  if ref in ['C1110','C1310','C1311']:fp='DDI_Verified:C_0603_1608Metric'
  if ref.startswith('R131'):fp='DDI_Verified:R_0603_1608Metric'
  if ref.startswith('#'):fp=''
  value=c['Value']+(' [DNP]' if c['Population']=='DNP' else '')
  inst=r(f'(symbol (lib_id {quote(lid)}) (at {x} {y} 0) (unit 1) (in_bom {"no" if ref.startswith("#") else "yes"}) (on_board {"no" if ref.startswith("#") else "yes"}) (dnp {"yes" if c["Population"]=="DNP" else "no"}) (uuid {uid(ref)}))')
  assert points or not c['pins'],(name,ref,lid)
  offset=max((abs(v[1]) for v in points.values()),default=0)+10.16
  for key,val in {'Reference':ref,'Value':value,'Footprint':fp,'Datasheet':('https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf' if ref=='U1100' else 'https://www.ti.com/lit/ds/symlink/tca9406.pdf' if ref=='U1310' else ''),'MPN':c['MPN'],'Manufacturer':c['Manufacturer'],'Rating':c['Rating'],'Population':c['Population'],'Note':c['Note'],'SourceSymbol':c['Symbol'],'RequestedFootprint':c['Footprint'],'DesignStatus':'SCHEMATIC REVIEW - NOT RELEASED'}.items():
   yy=y-offset+(2.54 if key=='Value' else 0);visible=key in ['Reference','Value'];inst.append(r(f'(property {quote(key)} {quote(val)} (at {x} {yy if visible else y} 0) (effects (font (size 1.27 1.27)) {"" if visible else "(hide yes)"}))'))
  for p in c['pins']:inst.append(r(f'(pin {quote(p["number"])} (uuid {uid(ref+"/pin/"+p["number"])}))'))
  inst.append(r(f'(instances (project "DDI_Phase2_2_R2" (path "/{rootid}/{sheetid}" (reference {quote(ref)}) (unit 1))))'))
  tree.append(inst)
  for p in c['pins']:
   px,py,a=points[p['number']];ax=round(x+px,4);ay=round(y-py,4)
   if p['net']=='NC':tree.append(r(f'(no_connect (at {ax} {ay}) (uuid {uid(ref+"nc"+p["number"])}))'));continue
   dx,dy={0:(-7.62,0),180:(7.62,0),90:(0,7.62),270:(0,-7.62)}[a];bx=round(ax+dx,4);by=round(ay+dy,4)
   tree.append(r(f'(wire (pts (xy {ax} {ay}) (xy {bx} {by})) (stroke (width 0) (type default)) (uuid {uid(ref+"wire"+p["number"])}))'))
   angle=180 if dx<0 else 0;justify='right' if angle==180 else 'left'
   tree.append(r(f'(global_label {quote(p["net"])} (shape passive) (at {bx} {by} {angle}) (effects (font (size 1.016 1.016)) (justify {justify})) (uuid {uid(ref+"label"+p["number"])}))'))
 (out/(name+'.kicad_sch')).write_text(re.sub(r'\\u([0-9a-fA-F]{4})',lambda m:chr(int(m[1],16)),dump(tree))+'\n',encoding='utf-8',newline='\n')
