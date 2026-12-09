"""Create a preserved-copy DIG/VCI DUT feedback revision; VDDI stays SRC."""
import csv,json,re,shutil,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'R2_REPAIRED_008'; OUT=ROOT/'R2_REPAIRED_009'
SELECTION={'R505':'FIT','R506':'DNP','R545':'FIT','R546':'DNP'}
def note(ref):
    return 'R009: '+('DUT feedback fitted; SRC link DNP.' if SELECTION[ref]=='FIT' else 'SRC feedback DNP; DUT link fitted.')+' Fit exactly one link; change only with power off.'
def main():
    assert not OUT.exists()
    before={p.relative_to(SRC).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in SRC.rglob('*') if p.is_file()}
    shutil.copytree(SRC,OUT)
    for name in ['B5_DIG','B5_VCI']:
        p=OUT/(name+'.kicad_sch'); lines=p.read_text(encoding='utf-8').splitlines()
        for i,line in enumerate(lines):
            for ref,pop in SELECTION.items():
                if '(property "Reference" "'+ref+'"' in line:
                    line=re.sub(r'\(dnp (yes|no)\)', '(dnp '+('yes' if pop=='DNP' else 'no')+')',line,count=1)
                    for key,val in [('Value','0R [DNP]' if pop=='DNP' else '0R'),('Population',pop),('Note',note(ref))]:
                        line=re.sub(r'(\(property "'+key+r'" )"[^"\n]*"',lambda m:m[1]+json.dumps(val),line,count=1)
            line=line.replace('/ SRC feedback','/ DUT feedback').replace('LOCAL jumper fitted / REMOTE jumper DNP','REMOTE jumper fitted / LOCAL jumper DNP').replace('SRC divider bypasses shunt; residual offset/leakage calibration required.','DUT divider adds nominal 5.333 uA through shunt; calibrate offset/leakage.').replace('(rev "R2-007")','(rev "R2-009")').replace('(rev "R2-008")','(rev "R2-009")')
            lines[i]=line
        p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    p=OUT/'DDI_Phase2_2_R2.kicad_sch';p.write_text(p.read_text(encoding='utf-8').replace('VDDI 1.8 V / 20 ohm 1W / remote feedback','VDDI 1.8 V / 20 ohm 1W / SRC feedback'),encoding='utf-8')
    p=OUT/'source_contract.json';data=json.loads(p.read_text(encoding='utf-8'))
    for c in data['components']:
        if c['ref'] in SELECTION:c.update(Population=SELECTION[c['ref']],Note=note(c['ref']))
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    p=OUT/'BOM.csv'
    with p.open(encoding='utf-8-sig',newline='') as f:r=csv.DictReader(f);keys=r.fieldnames;rows=list(r)
    for r in rows:
        if r['RefDes'] in SELECTION:r.update(Population=SELECTION[r['RefDes']],Note=note(r['RefDes']))
    with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
    p=OUT/'firmware_definitions.json';data=json.loads(p.read_text(encoding='utf-8'))
    data['policy'][0]='R009 DIG/VCI DUT feedback: nominal divider current 5.333uA is included in raw shunt current, including powered near-zero-current sleep. No automatic tare implemented; calibrate offset/leakage and divider before deriving DUT-only current. DIG SOVL0190 remains raw100uA; threshold review remains open.'
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (OUT/'README_R009_KO.md').write_text('''# R2-009 — DIG·VCI DUT 피드백

최신 선택: DIG R505 FIT / R506 DNP, VCI R545 FIT / R546 DNP. VDDI는 R525 DNP / R526 FIT로 SRC 피드백 유지.
각 쌍은 정확히 하나만 실장하며 무전원에서 변경합니다. 두 개 실장 시 션트 우회, 둘 다 미실장 시 피드백 단절입니다.
DIG DUT 목표 1.24 V, VCI DUT 목표 약 3.0 V. 분압 저항·션트·커패시터 값과 12채널은 유지합니다.
피드백 기준은 보드의 DUT 넷입니다. 별도 센스 배선이 없는 외부 케이블/커넥터 이후 전압까지 보장하는 의미는 아닙니다.

DIG·VCI의 분압 전류 약 5.333 µA가 션트 측정에 포함됩니다. 슬립 0은 전원 OFF가 아니라 DUT 소비가 거의 0이라는 뜻입니다. 원시값을 임의로 0 처리하지 않습니다. 자동 tare나 실행 펌웨어 변경은 없습니다.
VBUS 측정점은 기존 SRC 유지. 전원 안정화 후 측정 구간, current-only 설정과 모든 숫자 설정은 그대로입니다.

검증 결과는 ../R2_FIX_REPORTS_009/native/verification_summary.json을 참조하세요. ERC 통과는 DUT 피드백 루프 안정성의 증거가 아닙니다. 실제 DUT 부하/커패시터 및 루프 안정성은 미검증이며 제작 승인은 HOLD입니다.
기존 README/보고서는 이전 단계 이력이며 현재 실장 선택·검증 상태는 이 문서와 새 보고서가 우선합니다. 원본008은 보존했습니다.
''',encoding='utf-8')
    assert before=={p.relative_to(SRC).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in SRC.rglob('*') if p.is_file()}
    report=ROOT/'R2_FIX_REPORTS_009';report.mkdir(exist_ok=True)
    (report/'ORIGINAL_008_SHA256.json').write_text(json.dumps(before,indent=2)+'\n')
    print('Created R2_REPAIRED_009; original008 unchanged')
if __name__=='__main__':main()
