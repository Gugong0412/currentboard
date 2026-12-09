"""Preserve 010 and switch only VCI feedback population to SRC."""
import csv, hashlib, json, re, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'R2_REPAIRED_010'; OUT=ROOT/'R2_REPAIRED_011'
CHANGES={
 'R545':dict(Value='0R',Population='DNP',Note='R011: DUT feedback DNP; R546 SRC fitted. Fit exactly one link; change only with power off.'),
 'R546':dict(Value='0R',Population='FIT',Note='R011: SRC feedback fitted; R545 DUT DNP. Fit exactly one link; change only with power off.')}
def main():
 assert not OUT.exists()
 hashes={p.relative_to(SRC).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in SRC.rglob('*') if p.is_file()}
 shutil.copytree(SRC,OUT,ignore=shutil.ignore_patterns('svg'))
 report=ROOT/'R2_FIX_REPORTS_011';report.mkdir()
 p=OUT/'B5_VCI.kicad_sch';lines=p.read_text(encoding='utf-8').splitlines()
 for i,line in enumerate(lines):
  for ref,vals in CHANGES.items():
   if '(property "Reference" "'+ref+'"' not in line:continue
   line=re.sub(r'\(dnp (yes|no)\)','(dnp '+('yes' if vals['Population']=='DNP' else 'no')+')',line,count=1)
   for k,v in vals.items():
    if k=='Value' and vals['Population']=='DNP':v+=' [DNP]'
    line,n=re.subn(r'(\(property "'+k+r'" )"[^"\n]*"',lambda m:m[1]+json.dumps(v),line,count=1);assert n==1
  lines[i]=line.replace('100 ohm / DUT feedback','100 ohm / SRC feedback').replace('REMOTE jumper fitted / LOCAL jumper DNP','LOCAL jumper fitted / REMOTE jumper DNP').replace('DUT divider adds nominal 5.333 uA through shunt; calibrate offset/leakage.','SRC divider bypasses shunt; do not subtract divider current from DUT measurement.').replace('(rev "R2-009")','(rev "R2-011")')
 p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
 p=OUT/'DDI_Phase2_2_R2.kicad_sch'
 p.write_text(p.read_text(encoding='utf-8').replace('VCI 3.0 V / 100 ohm / remote feedback','VCI 3.0 V / 100 ohm / SRC feedback'),encoding='utf-8')
 p=OUT/'source_contract.json';data=json.loads(p.read_text(encoding='utf-8'))
 for c in data['components']:
  if c['ref'] in CHANGES:c.update(CHANGES[c['ref']])
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 p=OUT/'BOM.csv'
 with p.open(encoding='utf-8-sig',newline='') as f:r=csv.DictReader(f);keys=r.fieldnames;rows=list(r)
 for r in rows:
  if r['RefDes'] in CHANGES:r.update(CHANGES[r['RefDes']])
 with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
 p=OUT/'firmware_definitions.json';data=json.loads(p.read_text(encoding='utf-8'))
 data['policy'][0]='R011 DIG and VCI use SRC feedback. Their divider currents bypass the shunts; do not subtract DUT-divider offsets. DIG5ohm calibration and provisional SOVL0064 unchanged. VCI100ohm calibration unchanged. No sleep-zero forcing.'
 data['policy'][-1]='User-confirmed DUT DIG and VCI capacitance: 2.2uF each; external DUT capacitance, not a board BOM change. CHARGE-based averaging is intended; executable firmware implementation remains unverified.'
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (report/'ORIGINAL_010_SHA256.json').write_text(json.dumps(hashes,indent=2)+'\n')
 assert all(hashlib.sha256((SRC/p).read_bytes()).hexdigest()==h for p,h in hashes.items())
 (OUT/'README_R011_KO.md').write_text('''# R2-011 — VCI SRC 피드백

현재 기준은 이 문서입니다. 복사된 README_R009/R010 및 이전 상태 문서는 변경 이력입니다.
VCI: R545 DNP / R546 FIT, SRC 3.0V 설정. R547=100Ω 유지. DUT150µA에서 션트 강하15mV이며 배선/LDO 오차는 별도입니다.
DIG: R507=5Ω, R505 DNP / R506 FIT, SRC1.24V 유지. VDDI도 SRC 유지.
VCI 분압전류는 이제 션트를 우회하므로 DUT 측정값에서 분압전류를 빼지 않습니다. 환산계수·레지스터 숫자는 유지하며 실행 펌웨어 수정/검증은 별도입니다.
12채널, 배선, 커패시터, MCU 핀 배정은 변경하지 않았습니다. MCU_PIN_GUIDE_KO.md와 MCU_PIN_MAP.csv 참조.
새 검증은 ../R2_FIX_REPORTS_011/native, Capture는 ../R2_CAPTURE_SRC_014, SVG는 svg 폴더입니다.
R507 구매 MPN/풋프린트 적합성 미확정 및 기존 제작 HOLD 유지. ERC 통과는 실제 과도응답·정확도·하드웨어 검증이 아닙니다.
''',encoding='utf-8')
 print('Created R011; original010 preserved; changed R545/R546 only')
if __name__=='__main__':main()
