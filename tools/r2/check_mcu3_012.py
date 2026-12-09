"""Independent critical-pin, channel-preservation and deletion checks for R012."""
import json,hashlib,copy,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];NEW=ROOT/'R2_REPAIRED_012';OLD=ROOT/'R2_REPAIRED_011';OUT=ROOT/'R2_FIX_REPORTS_012'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def main():
 x=ET.parse(OUT/'native/verified_netlist.xml').getroot();nn={(n.get('ref'),n.get('pin')):net.get('name') for net in x.findall('./nets/net') for n in net.findall('node')};new={c['ref']:c for c in load(NEW/'source_contract.json')['components']};old={c['ref']:c for c in load(OLD/'source_contract.json')['components']}
 # Fixed physical pin expectations transcribed from manufacturer pinout, rather
 # than inferred by the exporter from its own schematic symbol.
 expected={'4':'CTRL_3V3','5':'MCU_VREF','6':'CTRL_3V3','7':'GND','8':'HSE_IN','9':'HSE_OUT','10':'MCU_NRST','11':'ALERT_VDDI_DIG_N','17':'I2C3_SDA','18':'I2C3_SCL','19':'EN_SYS_1V8','22':'MOS_I2C2_SCL_3V3','23':'MOS_I2C2_SDA_3V3','30':'GND','31':'CTRL_3V3','33':'USB_DM_MCU','34':'USB_DP_MCU','35':'SWDIO_MCU','36':'SWCLK_MCU','45':'I2C1_SCL','46':'I2C1_SDA','48':'MOSCATO_EN_3V3'}
 for p,n in expected.items():assert nn['U1100',p]==n,(p,n)
 for p in ['38','39','40','41']:assert nn['U1100',p].startswith('unconnected-')
 translator={'1':'MOS_I2C2_SDA_3V3','2':'GND','3':'SYS_1V8','4':'MOS_MCU_SDA_1V8','5':'MOS_MCU_SCL_1V8','6':'SYS_1V8','7':'CTRL_3V3','8':'MOS_I2C2_SCL_3V3'}
 for p,n in translator.items():assert nn['U1310',p]==n
 assert new['U1100']['MPN']=='STM32G0B1CBT6' and new['U1310']['MPN']=='TCA9406DCUR'
 for r,prefix in [('J1310','MOS_MCU'),('J1311','MOS_EXT'),('J1312','MOSCATO')]:
  assert nn[r,'1']==prefix+'_SDA_1V8' and nn[r,'2']=='GND' and nn[r,'3']==prefix+'_SCL_1V8'
 for pin in ['1','3']:assert len({nn[r,pin] for r in ['J1310','J1311','J1312']})==3
 assert nn['U1300','3']=='GND' and nn['U1300','6'].startswith('unconnected-') and nn['J1400','11'].startswith('unconnected-')
 assert not any('DDI_RESET' in n for n in nn.values());assert not {'R1301','R1303','R1305','TP1506','R1101','J1101','TP1501'}&set(new)
 rename={'I2C2_SCL':'I2C3_SCL','I2C2_SDA':'I2C3_SDA','I2C2_SCL_F':'I2C3_SCL_F','I2C2_SDA_F':'I2C3_SDA_F'}
 measured=[]
 for r,c in old.items():
  if c['block'].startswith(('B5','B7','B8')):
   before=copy.deepcopy(c)
   for p in before['pins']:p['net']=rename.get(p['net'],p['net'])
   assert before==new[r],('measurement circuit unexpectedly changed',r)
   measured.append(r)
 assert sum(c['Value']=='INA228AIDGSR' for c in new.values())==12
 for r,v,pop in [('R507','5','FIT'),('R505','0R','DNP'),('R506','0R','FIT'),('R545','0R','DNP'),('R546','0R','FIT'),('R525','0R','DNP'),('R526','0R','FIT')]:
  assert new[r]['Population']==pop
  if r!='R507':assert new[r]['Value']==v
 assert new['R507']['Value']==old['R507']['Value']
 oldfw=load(OLD/'firmware_definitions.json');fw=load(NEW/'firmware_definitions.json')
 assert fw['pins']==[dict(number=p['number'],port=p['name'],net=p['net']) for p in new['U1100']['pins']]
 assert 'mcu_pins' not in fw
 for before,after in zip(oldfw['channels'],fw['channels']):
  b=copy.deepcopy(before)
  if b['rail'].startswith('VGL'):b['bus']=3
  assert b==after
 assert len(fw['channels'])==12
 hashes=load(OUT/'ORIGINAL_011_SHA256.json')
 assert all(hashlib.sha256((OLD/p).read_bytes()).hexdigest()==h for p,h in hashes.items())
 evidence=load(OUT/'native/verification_summary.json');assert evidence['erc']['violation_count']==0 and not evidence['errors']
 summary=dict(status='PASS',mcu_critical_physical_pins=len(expected),translator_physical_pins=8,headers_mutually_separate=True,ddi_reset_removed=True,measurement_components_preserved=len(measured),measurement_channels=12,firmware_channel_math_preserved=True,original011_files_unchanged=len(hashes),native_checks=evidence['checks_executed'],erc_violations=0,hardware_test=False,executable_firmware=False)
 (OUT/'CHANGE_INVARIANTS.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8');print(json.dumps(summary))
if __name__=='__main__':main()
