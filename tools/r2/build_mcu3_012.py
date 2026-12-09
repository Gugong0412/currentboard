"""R012: G0B1 three I2C buses, MOSCATO selection headers, no DDI reset.
Original R011 is preserved. Manufacturer pin numbers explicitly encoded below.
"""
import copy,csv,hashlib,json,re,shutil,uuid,collections
from pathlib import Path
from build_capture_integrated import read,dump,Quoted as Q
from export_b5_vci_edif import children,one,props
ROOT=Path(__file__).resolve().parents[2];SRC=ROOT/'R2_REPAIRED_011';OUT=ROOT/'R2_REPAIRED_012';REPORT=ROOT/'R2_FIX_REPORTS_012'
DELETED={'R1301','R1303','R1305','TP1506','R1101','J1101','TP1501'}
RENAMES={'I2C2_SCL':'I2C3_SCL','I2C2_SDA':'I2C3_SDA','I2C2_SCL_F':'I2C3_SCL_F','I2C2_SDA_F':'I2C3_SDA_F','MCU_VDDA':'MCU_VREF'}
MCU_NAMES='PC13 PC14 PC15 VBAT VREF+ VDD_VDDA VSS_VSSA PF0_OSC_IN PF1_OSC_OUT PF2_NRST PA0 PA1 PA2 PA3 PA4 PA5 PA6 PA7 PB0 PB1 PB2 PB10 PB11 PB12 PB13 PB14 PB15 PA8 PA9 VSS VDDIO2 PA10 PA11 PA12 PA13 PA14_BOOT0 PA15 PD0 PD1 PD2 PD3 PB3 PB4 PB5 PB6 PB7 PB8 PB9'.split()
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'currentboard/R012/'+s))
def write(p,s):p.write_text(re.sub(r'\\u([0-9a-fA-F]{4})',lambda m:chr(int(m[1],16)),s),encoding='utf-8',newline='\n')
def js(p,d):write(p,json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def pin(num,name,net,typ='passive'):return dict(number=str(num),name=name,net=net,type=typ)
def main():
 assert not OUT.exists()
 shutil.copytree(SRC,OUT,ignore=shutil.ignore_patterns('svg','MCU_PIN_MAP.csv','MCU_PIN_GUIDE_KO.md'))
 REPORT.mkdir()
 js(REPORT/'ORIGINAL_011_SHA256.json',{p.relative_to(SRC).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in SRC.rglob('*') if p.is_file()})
 model=json.loads((SRC/'source_contract.json').read_text(encoding='utf-8')); old={c['ref']:copy.deepcopy(c) for c in model['components']}; cs={r:copy.deepcopy(c) for r,c in old.items() if r not in DELETED}
 # Rename only complete net tokens, including drawings, contract and metadata.
 def rename(s):
  for a,b in sorted(RENAMES.items(),key=lambda x:-len(x[0])):s=re.sub(r'(?<![A-Za-z0-9_])'+a+r'(?![A-Za-z0-9_])',b,s)
  return s
 for p in OUT.glob('*.kicad_sch'):write(p,rename(p.read_text(encoding='utf-8')))
 cs=json.loads(rename(json.dumps(cs,ensure_ascii=False)))
 for extra in json.loads((SRC/'schematic_additions.json').read_text(encoding='utf-8')):
  cs[extra['ref']]=json.loads(rename(json.dumps(extra,ensure_ascii=False)))
 # Exact GP LQFP48 mapping, DS13560 Rev6 Figure5 / Table12, NOT N suffix.
 byport={p['name']:p['net'] for p in old['U1100']['pins']}
 byport.update(PA6='I2C3_SDA',PA7='I2C3_SCL',PB0='EN_SYS_1V8',PB9='MOSCATO_EN_3V3',PB10='MOS_I2C2_SCL_3V3',PB11='MOS_I2C2_SDA_3V3',VREF_plus='MCU_VREF',VDD_VDDA='CTRL_3V3',VSS_VSSA='GND',PF2_NRST='MCU_NRST',PA14_BOOT0='SWCLK_MCU')
 byport['VREF+']='MCU_VREF'
 mcu=[]
 for i,name in enumerate(MCU_NAMES,1):
  net=byport.get(name,'NC');typ='power_in' if name in ['VBAT','VREF+','VDD_VDDA','VSS_VSSA','VSS','VDDIO2'] else 'bidirectional'
  if name=='PF0_OSC_IN':typ='input'
  if name=='PF1_OSC_OUT':typ='output'
  mcu.append(pin(i,name,net,typ))
 cs['U1100'].update(Value='STM32G0B1CBT6',MPN='STM32G0B1CBT6',Symbol='Project:STM32G0B1CBT6_GP',pins=mcu,Rating='3.3V operation; 64MHz max; GP LQFP48; three I2C; USB FS',Note='R012: DS13560 Rev6 GP pinout (NOT N variant). SWD PA13/PA14. Flash boot via option bytes; no external BOOT0 jumper. Firmware migration REQUIRED.')
 cs['U1300']['pins'][2]['net']='GND';cs['U1300']['pins'][5]['net']='NC'
 cs['U1300']['Note']='R012: EN translation only. Unused A2 pin3 tied GND; unused B2 pin6 NC. DDI RESET removed.'
 p=next(p for p in cs['J1400']['pins'] if p['number']=='11');p.update(name='RESERVED_NC',net='NC')
 cs['J1400']['Note']='R012: pin11 reserved NC; DDI RESET driven externally and not routed by this board.'
 cs['U900']['pins'] += [pin('SDA','SDA_LOGICAL','MOSCATO_SDA_1V8','bidirectional'),pin('SCL','SCL_LOGICAL','MOSCATO_SCL_1V8','bidirectional')]
 cs['U900']['Note']='R012: functional placeholder only. SDA/SCL are logical port IDs, NOT manufacturer pad numbers. Confidential MOSCATO pin mapping remains user supplied.'
 cs['TP1503']['pins'][0]['net']='MOSCATO_EN_3V3';cs['TP1503']['Value']='MOSCATO_EN_3V3';cs['TP1503']['Note']='R012: PB9 now MOSCATO EN, no longer spare.'
 # MCU power: merged VDD/VDDA, separate VREF and VDDIO2 local decoupling.
 for r,note in {'C1100':'100nF at U1100 pin6 VDD/VDDA','C1101':'100nF at U1100 pin31 VDDIO2','C1102':'Extra CTRL_3V3 local bypass','C1103':'100nF at U1100 pin4 VBAT','C1104':'4.7uF near U1100 pin6','R1103':'0R supply link to VREF+ pin5; not VDDA; internal VREFBUF disabled','C1105':'1uF on VREF+ pin5','C1106':'100nF on VREF+ pin5','#FLG1100':'ERC power declaration after R1103 VREF supply link'}.items():cs[r]['Note']='R012: '+note
 cs['#FLG1100']['function']='VREF power declaration'
 def new(ref,value,mpn,man,fp,pins,kind='B13',note='',pop='FIT',rating=''):
  cs[ref]=dict(block=kind,ref=ref,function=note,Value=value,MPN=mpn,Manufacturer=man,Symbol='Project:'+ref,Footprint=fp,Rating=rating,Population=pop,Note=note,Unit_USD=None,pins=pins)
 def passive(ref,val,n1,n2,kind='B13',pop='FIT',note=''):
  c=copy.deepcopy(cs['C1100'] if ref.startswith('C') else cs['R1300']);c.update(ref=ref,block=kind,Value=val,Population=pop,Note=note,function=note);c['pins']=[pin(1,'1',n1),pin(2,'2',n2)];cs[ref]=c
 passive('C1110','4.7u','CTRL_3V3','GND','B11',note='R012: 4.7uF local bulk at U1100 VDDIO2 pin31')
 new('U1310','TCA9406DCUR','TCA9406DCUR','Texas Instruments','Package_SO:VSSOP-8_2.3x2mm_P0.5mm',[
  pin(1,'SDA_B','MOS_I2C2_SDA_3V3','bidirectional'),pin(2,'GND','GND','power_in'),pin(3,'VCCA','SYS_1V8','power_in'),pin(4,'SDA_A','MOS_MCU_SDA_1V8','bidirectional'),pin(5,'SCL_A','MOS_MCU_SCL_1V8','bidirectional'),pin(6,'OE','SYS_1V8','input'),pin(7,'VCCB','CTRL_3V3','power_in'),pin(8,'SCL_B','MOS_I2C2_SCL_3V3','bidirectional')],note='R012: A=1.8V, B=3.3V; OE tied VCCA. Internal10k pullups each bus pin; external pullups included in RC budget.',rating='SCPS221G DCU8 pinout; I2C Fm+1MHz target; no direct3.3V to MOSCATO')
 for r,n in [('C1310','CTRL_3V3'),('C1311','SYS_1V8')]:passive(r,'100n',n,'GND',note='R012: translator local supply bypass')
 for r,n in [('R1310','MOS_I2C2_SDA_3V3'),('R1311','MOS_I2C2_SCL_3V3')]:passive(r,'2.2k','CTRL_3V3',n,note='R012: MCU-side pullup; parallel internal10k => nominal1.803k')
 for r,n in [('R1312','MOSCATO_SDA_1V8'),('R1313','MOSCATO_SCL_1V8')]:passive(r,'2.2k','SYS_1V8',n,note='R012: target pullup; external mode conservative RC cap<=64pF for120ns rise; adapter pullups must be counted')
 for r,prefix,title in [('J1310','MOS_MCU','MCU 1V8 I2C'),('J1311','MOS_EXT','EXT 1V8 I2C'),('J1312','MOSCATO','MOSCATO I2C')]:
  new(r,title,'TBD-1x03-2.54mm','TBD','Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',[pin(1,'SDA',prefix+'_SDA_1V8'),pin(2,'GND','GND'),pin(3,'SCL',prefix+'_SCL_1V8')],note='R012: SDA/GND/SCL only; no power output. Connect J1312 to EXACTLY ONE of J1310/J1311 using removable jumpers. Never bridge both masters.',rating='1.8V signals only; connector MPN pending')
 for r,net in [('TP1310','MOS_EXT_SDA_1V8'),('TP1311','MOS_EXT_SCL_1V8')]:
  c=copy.deepcopy(cs['TP1503']);c.update(ref=r,block='B13',Value=net,Note='R012: external adapter signal scope pad; connects only to external header until jumper fitted');c['pins']=[pin(1,'1',net)];cs[r]=c
 # Identify original references on each sheet before replacing selected drawings.
 sheetrefs={};trees={}
 for p in OUT.glob('*.kicad_sch'):
  t=read(p.read_text(encoding='utf-8'));trees[p.stem]=t;sheetrefs[p.stem]=[props(s)['Reference'] for s in children(t,'symbol') if props(s)['Reference'] in cs]
 sheetrefs['B11_POWER'].append('C1110');sheetrefs['B13_I2C']=['U1310','C1310','C1311','R1310','R1311','R1312','R1313','J1310','J1311','J1312','TP1310','TP1311']
 root=trees['DDI_Phase2_2_R2'];rootid=one(root,'uuid')[1];paths={props(s)['Sheetname']:one(s,'uuid')[1] for s in children(root,'sheet')};paths['B13_I2C']=uid('sheet/B13_I2C')
 newsh=copy.deepcopy(children(root,'sheet')[-1]);one(newsh,'uuid')[1]=paths['B13_I2C'];one(newsh,'at')[1:]=['157.48','340'];
 for p in children(newsh,'property'):
  if p[1]=='Sheetname':p[2]=Q('B13_I2C')
  if p[1]=='Sheetfile':p[2]=Q('B13_I2C.kicad_sch')
  a=one(p,'at');a[1]='157.48'
 one(one(one(one(newsh,'instances'),'project'),'path'),'page')[1]=Q('37');root.insert(-1,newsh)
 for n in root:
  if isinstance(n,list) and n and n[0]=='text':n[1]=Q(str(n[1]).replace('STM32F072','STM32G0B1').replace('MOSCATO EN + DDI RESET','MOSCATO EN only').replace('MOSCATO EN and DDI reset','MOSCATO EN only'))
 write(OUT/'DDI_Phase2_2_R2.kicad_sch',dump(root)+'\n')
 regenerated=['B11_CORE','B11_POWER','B11_DEBUG','B13','B13_I2C','B9','B14','B15']
 from schematic_mcu3_helpers import render_sheet
 for name in regenerated:render_sheet(OUT,name,trees.get(name),[cs[r] for r in sheetrefs[name]],rootid,paths[name])
 lib=read((OUT/'DDI_Project.kicad_sym').read_text(encoding='utf-8'))
 for name in regenerated:
  for sym in children(one(read((OUT/(name+'.kicad_sch')).read_text(encoding='utf-8')),'lib_symbols'),'symbol'):
   newlib=copy.deepcopy(sym);newlib[1]=Q(str(newlib[1]).split(':')[-1]);lib.append(newlib)
 write(OUT/'DDI_Project.kicad_sym',dump(lib)+'\n')
 model['components']=list(cs.values());netnodes=collections.defaultdict(list)
 for c in cs.values():
  for p in c['pins']:
   if p['net']!='NC':netnodes[p['net']].append(c['ref']+'.'+p['number'])
 model['nets']=[dict(name=n,nodes=sorted(nodes),scope='GLOBAL') for n,nodes in sorted(netnodes.items())]
 model['variant']='R012 G0B1 3xI2C; MOSCATO1.8V headers; DDI RESET removed; 12 measurement channels preserved'
 model['interfaces']=json.loads(rename(json.dumps(model.get('interfaces',{}),ensure_ascii=False)))
 model['global_labels_by_sheet']={}
 for f in OUT.glob('*.kicad_sch'):
  t=read(f.read_text(encoding='utf-8'));model['global_labels_by_sheet'][f.stem]=sorted({str(l[1]) for l in children(t,'global_label')})
 model['note']='R012 current contract. Physical MOSCATO implementation remains user supplied. 3 connector signal pairs remain separate until removable jumpers connect them.'
 js(OUT/'source_contract.json',model)
 with (OUT/'BOM.csv').open('w',encoding='utf-8-sig',newline='') as f:
  fields=['RefDes','Sheet','Value','MPN','Manufacturer','Population','RequestedFootprint','Rating','Note'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
  for c in cs.values():w.writerow(dict(RefDes=c['ref'],Sheet=c['block'],Value=c['Value'],MPN=c['MPN'],Manufacturer=c['Manufacturer'],Population=c['Population'],RequestedFootprint=c['Footprint'],Rating=c['Rating'],Note=c['Note']))
 fw=json.loads((OUT/'firmware_definitions.json').read_text(encoding='utf-8'))
 for c in fw['channels']:
  if c['rail'].startswith('VGL'):c['bus']=3
 fw['pins']=[dict(number=p['number'],port=p['name'],net=p['net']) for p in mcu]
 fw.pop('mcu_pins',None)
 # Do not reuse F072 timing register values on a different peripheral clock tree.
 fw['clock']=dict(HSE_Hz=8000000,system_Hz=64000000,timer_Hz=64000000,USB_source='HSI48 with CRS; implementation/validation required',PLL='G0B1 configure from8MHz HSE; old F072 multiplier/registers invalid',status='DESIGN_TARGET_NOT_EXECUTABLE_FIRMWARE')
 fw['I2C']=dict(buses=[dict(bus=1,SCL='PB6 AF6',SDA='PB7 AF6',purpose='10 INA228',target_Hz=400000),dict(bus=2,SCL='PB10 AF6',SDA='PB11 AF6',purpose='MOSCATO via TCA9406 1.8V',target_Hz=1000000),dict(bus=3,SCL='PA7 AF9',SDA='PA6 AF9',purpose='VGL isolated INA228',target_Hz=400000)],TIMINGR=None,status='RECALCULATE_PER_BUS; rise/fall/filter/clock/ES0548 workarounds must be validated')
 fw['TIM2']['pin']='PA0 AF2';fw['TIM2']['status']='G0B1 64MHz target; revalidate timer register setup; no executable firmware built'
 fw['policy']=[rename(s).replace('Assert DDI_RESET and MOS_EN low','Assert MOS_EN low; DDI reset is external') for s in fw['policy']]+['R012: no DDI RESET output. PA14 is SWCLK/BOOT0; use SWD and Flash boot option bytes. Disable unused UCPD dead-battery functions at startup.','R012: MOSCATO I2C2 at1MHz is a design target, NOT cable-level qualification. External1.8V master connects to J1312 through J1311; MCU path through J1310; only one master connected.']
 js(OUT/'firmware_definitions.json',fw)
 header=(OUT/'Firmware_Definitions.h').read_text(encoding='utf-8');header=header.replace('"VGL1",2,','"VGL1",3,').replace('"VGL2",2,','"VGL2",3,');header=re.sub(r'#define DDI_I2C_TIMINGR .*\n','#define DDI_MCU_MIGRATION_REQUIRED 1u\n/* No validated G0B1 TIMINGR yet; calculate per bus. */\n',header);header=header.replace('DDI_I2C2_SIDE1_CAP','DDI_I2C3_SIDE1_CAP').replace('DDI_TIMER_HZ 48000000u','DDI_TIMER_HZ 64000000u');write(OUT/'Firmware_Definitions.h',header)
 js(REPORT/'CHANGE_SCOPE.json',dict(deleted=sorted(DELETED),added=sorted(set(cs)-set(old)),changed=sorted(r for r in set(cs)&set(old) if cs[r]!=old[r]),regenerated_sheets=regenerated,net_renames=RENAMES))
 js(OUT/'schematic_additions.json',[c for r,c in cs.items() if r.startswith('#')])
 pm=json.loads((OUT/'placement_manifest.json').read_text(encoding='utf-8'));pm['sheets']['B13_I2C']=paths['B13_I2C'];pm['R012_regenerated_sheets']=regenerated;js(OUT/'placement_manifest.json',pm)
 # Carry valid local footprints for the two newly bound ICs and generic headers.
 fproot=Path('C:/Program Files/KiCad/10.0/share/kicad/footprints')
 for lib,name in [('Package_QFP','LQFP-48_7x7mm_P0.5mm'),('Package_SO','VSSOP-8_2.3x2mm_P0.5mm'),('Connector_PinHeader_2.54mm','PinHeader_1x03_P2.54mm_Vertical')]:shutil.copyfile(fproot/(lib+'.pretty')/(name+'.kicad_mod'),OUT/'DDI_Verified.pretty'/(name+'.kicad_mod'))
 print('Created R012:',len(cs),'contract components; MCU48; 12channels; DDI RESET removed')
if __name__=='__main__':main()
