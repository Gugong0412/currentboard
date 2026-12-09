"""Preserved-copy DIG 5 ohm/SRC revision. No VCI changes."""
import csv,json,re,shutil,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];SRC=ROOT/'R2_REPAIRED_009';OUT=ROOT/'R2_REPAIRED_010'
CHANGES={
'R505':{'Value':'0R','Population':'DNP','Note':'R010: DUT feedback DNP; R506 SRC fitted. Fit exactly one link; change only with power off.'},
'R506':{'Value':'0R','Population':'FIT','Note':'R010: SRC feedback fitted; R505 DUT DNP. Fit exactly one link; change only with power off.'},
'R507':{'Value':'5R','MPN':'TBD-5R-2512-0.1PCT-1W','Manufacturer':'TBD','Rating':'5 ohm; target 0.1%, <=25ppm/C, >=1W; procurement and derating UNVERIFIED','Note':'R010: 5 ohm SRC feedback. Exact MPN pending; old 20 ohm MPN invalid. Existing 2512 two-terminal Kelvin split-pad footprint provisional. Regulated 1.24V short: 0.308W; 3.3V fault: 2.178W; hardware protection not qualified.'}}
def main():
 assert not OUT.exists();shutil.copytree(SRC,OUT)
 report=ROOT/'R2_FIX_REPORTS_010';report.mkdir(exist_ok=True)
 hashes={p.relative_to(SRC).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in SRC.rglob('*') if p.is_file()}
 p=OUT/'B5_DIG.kicad_sch';lines=p.read_text(encoding='utf-8').splitlines()
 for i,line in enumerate(lines):
  for ref,vals in CHANGES.items():
   if '(property "Reference" "'+ref+'"' not in line:continue
   vals=dict(vals)
   if 'Population' in vals:line=re.sub(r'\(dnp (yes|no)\)','(dnp '+('yes' if vals['Population']=='DNP' else 'no')+')',line,count=1)
   if vals.get('Population')=='DNP':vals['Value']+=' [DNP]'
   for k,v in vals.items():line=re.sub(r'(\(property "'+k+r'" )"[^"\n]*"',lambda m:m[1]+json.dumps(v),line,count=1)
  line=line.replace('20 ohm 1W / DUT feedback','5 ohm / SRC feedback').replace('REMOTE jumper fitted / LOCAL jumper DNP','LOCAL jumper fitted / REMOTE jumper DNP').replace('DUT divider adds nominal 5.333 uA through shunt; calibrate offset/leakage.','SRC divider bypasses shunt; 5 ohm MPN and fault rating pending.').replace('(rev "R2-009")','(rev "R2-010")')
  lines[i]=line
 p.write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 p=OUT/'DDI_Phase2_2_R2.kicad_sch';p.write_text(p.read_text(encoding='utf-8').replace('VDDI_DIG 1.24 V / 20 ohm 1W / remote feedback','VDDI_DIG 1.24 V / 5 ohm / SRC feedback'),encoding='utf-8',newline='\n')
 p=OUT/'B7_VDDI_DIG.kicad_sch';p.write_text(p.read_text(encoding='utf-8').replace('Raw 100uA threshold: 0x0190. 120Hz blank is shorter than ADC cadence; use asynchronous averaging.','5 ohm: raw 100uA provisional threshold = 0x0064. Threshold purpose requires review.'),encoding='utf-8',newline='\n')
 p=OUT/'source_contract.json';data=json.loads(p.read_text(encoding='utf-8'))
 for c in data['components']:
  if c['ref'] in CHANGES:c.update(CHANGES[c['ref']])
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
 p=OUT/'BOM.csv'
 with p.open(encoding='utf-8-sig',newline='') as f:r=csv.DictReader(f);keys=r.fieldnames;rows=list(r)
 for r in rows:
  if r['RefDes'] in CHANGES:r.update(CHANGES[r['RefDes']])
 with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
 p=OUT/'firmware_definitions.json';data=json.loads(p.read_text(encoding='utf-8'));c=next(c for c in data['channels'] if c['ref']=='U700');c.update(R_ohm=5.0,CURRENT_LSB_A=6.25e-8,full_scale_current_A=.032768,SOVL=100)
 data['policy'][0]='R010 DIG 5 ohm SRC feedback: divider bypasses shunt; do not subtract 5.333uA. VCI DUT divider remains included. SHUNT_CAL4096 with CURRENT_LSB62.5nA. SOVL0064 preserves provisional raw100uA, NOT an approved overcurrent protection limit. No sleep-zero forcing.'
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
 p=OUT/'Firmware_Definitions.h';text=p.read_text(encoding='utf-8');old='{"U700","VDDI_DIG",1,0x40u,20,1.5625e-08,0xAB28u,0x1000u,0x0190u}'
 assert old in text;text=text.replace(old,'{"U700","VDDI_DIG",1,0x40u,5,6.25e-08,0xAB28u,0x1000u,0x0064u}');p.write_text(text,encoding='utf-8',newline='\n')
 assert abs(13107.2e6*c['CURRENT_LSB_A']*c['R_ohm']-c['SHUNT_CAL'])<1e-8
 assert abs(c['SOVL']*5e-6/c['R_ohm']-100e-6)<1e-12
 (report/'ORIGINAL_009_SHA256.json').write_text(json.dumps(hashes,indent=2)+'\n')
 assert all(hashlib.sha256((SRC/p).read_bytes()).hexdigest()==h for p,h in hashes.items())
 (OUT/'README_R010_KO.md').write_text('''# R2-010 DIG 5Ω + SRC 피드백

DIG R507=5Ω, R505 DNP/R506 FIT. SRC 설정1.24V. VCI는009의 DUT 피드백, VDDI는SRC 그대로 유지합니다. 12채널/배선/커패시터 변경 없음.
기존 README_R009 등은 이력이며 현재 선택은 이 문서가 우선합니다.
R507의 기존20Ω MPN은 제거했습니다. 정확한5Ω,0.1%,25ppm/°C 이하,1W 이상2512 구매품은 미확정(TBD)이며 풋프린트도 최종구매품 대조가 필요합니다. 값5Ω를5.1Ω로 대체하지 않았습니다.
펌웨어 정의: R=5Ω, CURRENT_LSB=62.5nA, SHUNT_CAL=4096, ADCRANGE0. 원시100µA 기준을 유지하도록 SOVL=0x0064. 이는 기존잠정임계값 보존이며 정상1.5~3mA보다 낮으므로 최종보호설정 승인 아님. 실행펌웨어 업로드는 하지 않았습니다.
DIG 분압전류는 션트를 우회하므로5.333µA를 빼지 않습니다. VCI 분압전류는 기존대로 측정에 포함됩니다. 전환포함±10mV를 보장하는 수정이 아닙니다.
새 넷리스트/ERC는 ../R2_FIX_REPORTS_010/native 참조. 구매품/PCB/실제Capture import/전원동작/보호검증 전 제작HOLD 유지.
''',encoding='utf-8',newline='\n')
 print('Created010; DIG only; original009 preserved')
if __name__=='__main__':main()
