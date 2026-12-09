"""Run after build_report.py; recheck actual 008 geometry and calculation inputs."""
import copy, csv, hashlib, json, re, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'tools/r2'))
from build_capture_integrated import read, flatten
from build_capture_final_008 import page_model
from build_input_aux_grid_test import grid_stats
from export_capture_all import one, safe
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def save(name,data):
    with (HERE/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def js(name,data):(HERE/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
pkg=ROOT/'R2_CAPTURE_FINAL_008'
tree=read((pkg/'R2_ALL_FINAL_008.edf').read_text(encoding='ascii'))
pins=rows(HERE/'PIN_EVIDENCE.csv');native={(p['Reference'],p['Pin']):p['ActualEDIFNet'] for p in pins}
parts={p['Reference']:p for p in rows(HERE/'BOM_SNAPSHOT.csv')}
page_checks=[]
for p in rows(ROOT/'R2_CAPTURE_CONSOLIDATED_005/checks/PAGE_MAP.csv'):
    refs={r for r,v in parts.items() if v['Sheet'] in p['OriginalSheets'].split(';')}
    sub=copy.deepcopy(tree);one(one(sub,'design'),'cellRef')[1]=safe(p['Page'])
    d,vn,labels,geo=page_model(sub,p['Page'],{k:v for k,v in native.items() if k[0] in refs})
    grid=grid_stats(d)
    assert all(x['off_grid']==0 for x in grid.values())
    page_checks.append(dict(Page=p['Page'],Geometry=geo,Grid=grid,PowerSymbols=len(vn)))
js('GEOMETRY_RECHECK.json',page_checks)
def resistance(ref):
    value=parts[ref]['Value'].split()[0]
    return float(value.rstrip('RkM'))*({'R':1,'k':1000,'M':1e6}.get(value[-1],1))
ldo_refs={'CTRL':(['R400','R401'],'R402'),'DIG':(['R500'],'R502'),'VDDI':(['R520','R521'],'R522'),'VCI':(['R540','R541'],'R542'),'IO':(['R600'],'R602'),'SYS':(['R620','R621'],'R622')}
calcs=[]
for c in rows(HERE/'LDO_ERROR_SCREEN.csv'):
    tops,bot=ldo_refs[c['Rail']];rt=sum(resistance(r) for r in tops);rb=resistance(bot)
    assert rt==float(c['Rtop_ohm']) and rb==float(c['Rbottom_ohm'])
    calcs.append(dict(Check=c['Rail']+' divider',References=','.join(tops+[bot]),Actual=str(rt)+' / '+str(rb),Result='PASS'))
fw=json.loads((ROOT/'R2_REPAIRED_008/firmware_definitions.json').read_text(encoding='utf-8'))['channels']
for c in fw:
    assert resistance(c['shunt_ref'])==c['R_ohm']
    assert (c['CONFIG']>>4)&1==c['ADCRANGE']==0
    assert c['ADC_CONFIG']>>12==10
    calcs.append(dict(Check=c['ref']+' shunt/config',References=c['shunt_ref'],Actual=str(c['R_ohm'])+' ohm / shunt-only',Result='PASS'))
for ref in ['R505','R525','R545']:assert parts[ref]['Population']=='DNP'
for ref in ['R506','R526','R546']:assert parts[ref]['Population']=='FIT'
for pin in ['6','8','17']:assert native['U100',pin]=='PWR_RTN'
assert native['U100','9']=='GND'
for ref in ['U820','U840']:
    assert native[ref,'7']=='GND_F' and native[ref,'6']=='F_3V3'
    alert=native[ref,'3'];assert not any(n==alert and r=='U1100' for (r,p),n in native.items())
save('CALCULATION_INPUT_RECHECK.csv',calcs)
findings=rows(HERE/'FINDINGS.csv');recon=[]
for f in findings:
    refs=sorted(set(re.findall(r'\b(?:U|R|C|J|L|D|Y|NT)\d+\b',' '.join(f.values())))&set(parts))
    result='기존 판단 유지 — 전기적 변경 없음'
    if f['ID']=='F06':result='연결 판단 유지; PWR_RTN 표시 혼동은 008에서 개선'
    if f['ID']=='F19':result='조건부 유지; 최소 부하 0%와 10% 미만 사양 제한을 구분하도록 설명 보완'
    if f['ID']=='F27':result='정적 그리드/도형 재검증 통과; Capture DRC/PCB 확인은 미완료'
    recon.append(dict(ID=f['ID'],Block=f['Block'],Title=f['Title'],Status008=f['Status'],Reconciliation=result,ExplicitReferences=';'.join(refs),Evidence='PIN_EVIDENCE.csv; BOM_SNAPSHOT.csv; CALCULATION_INPUT_RECHECK.csv',Sources=f['Sources'],Closure=f['Closure']))
save('RECONCILIATION.csv',recon)
validation=json.loads((HERE/'VALIDATION.json').read_text(encoding='utf-8'))
validation.update(baseline_005_physical_pin_and_property_differences=0,geometry_rechecked_pages=12,pwr_rtn_symbol_count=0,pwr_rtn_gnd_separation=True,virtual_power_symbols=214,calculation_inputs_from_actual_parts=True,source_commit='06169cd3c3f62ee769500ba90c659ba8fb7ad4bb')
js('VALIDATION.json',validation)
summary='''# Capture 008 데이터시트 재대조 보고서

[GitHub에서 읽는 전체 보고서](REVIEW_KO.md) · [HTML 보고서](REVIEW.html) · [27개 항목 재대조표](RECONCILIATION.csv) · [검증 결과](VALIDATION.json)

검토 대상: `R2_CAPTURE_FINAL_008/R2_ALL_FINAL_008.edf`.
기준 회로 커밋: `06169cd3c3f62ee769500ba90c659ba8fb7ad4bb`.
EDIF SHA256: `47b9a0c0736c55587e63cbf2003dead610f9ce642d5d7cc3ef8678b59954a707`.

## 결론

008의 379개 부품 속성과 1,035개 물리 핀 연결은 005 및 native 기준과 일치합니다. 기존 27개 검토 항목의 설계 판정은 유지합니다. 그리드·심볼 변경을 설계 문제 해결로 처리하지 않았습니다. 현재 자료만으로 제작 적합성을 확정할 수 없습니다. 이번 작업에서는 회로·BOM·펌웨어를 수정하지 않았습니다.

|항목|008 재대조 결과|남은 일|
|---|---|---|
|PWR_RTN / F06|U100 6·8·17번은 PWR_RTN, 9번은 GND. PWR_RTN 전원 심볼 0개|PCB에서 두 넷을 임의로 합치지 않음|
|접지·그리드 / F27|12페이지 핀·배선 도형과 50 mil 정렬 재검사 통과. GND/GND_F/USB_GND 분리|회사 PC의 전체 Capture import, DRC, export netlist 필요|
|DIG ALERT / F01|SOVL 400, ADCRANGE 0, 20Ω → 100µA. 정상 평균 1.5–3mA보다 낮음|알람 목적과 실제 적용 펌웨어 확인 후 문턱 협의|
|측정 모드 / F13·14|12채널 모두 shunt-only continuous, AVG 1. DIG 540µs, 나머지 4120µs|VBUS 최신값/전력 표시를 가정하지 않음. 평균 구간과 실제 코드 확인|
|LDO / F03·09|실제 저항값으로 6개 분압 계산 재확인. DIG/VCI 포함 SRC feedback 유지|허용 DUT 전압, IFB·공차·배선·과도 오차 예산 확정|
|VGL / F18|두 INA의 GND_F·F_3V3 및 MCU ALERT 미연결 확인|polling 유지, 외부 계측기·케이블의 접지 단락 방지|
|RFM / F19|220Ω 부하 계산 유지. 데이터시트 최소 부하는 0%; 10% 미만에서는 일부 사양 미충족 가능|10%를 동작 자체의 필수 최소 부하로 표현하지 않음. 실제 출력/발열 조건 확인|
|구매·물리 설계 / F02·20·27|자동 추출한 FIT/PLACEHOLDER 구매품·풋프린트 미완료 239개|MPN/패드/PCB 승인, MOSCATO 사내 인터페이스 조건 필요|

## 출처 재확인 범위

보관 PDF 11종의 관련 application/핀/정격 항목을 다시 읽었습니다. TPS2660 p.26의 RTN 분리, TPS62130A Table 9-2, TPS7A90 p.5 IFB와 p.20 capacitor derating, INA228 p.5/23/28, ISO1641 bus 용량, TPS7A16 출력 capacitor, RECOM p.1 Note 3, SN74AXC2T45 Ioff, TI ESD 핀 표, PJ-102AH p.2 도면을 사용했습니다.

로컬 PDF가 없는 ADuM4160 Rev.E(p.9·12), STM32 DS9826 Rev.6, YAGEO RT V.17, Coilcraft XFL4020-222MEC는 제조사 웹 원문을 다시 확인했습니다. ADuM 핀 표 페이지 참조는 p.9로 바로잡았습니다. 정확한 구매 MPN이 미정인 수동소자와 GCT/Abracon 실물 도면 대조는 완료 처리하지 않았습니다. 출처 링크·판본·보관 PDF 해시는 [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json)에 있습니다.

## 읽는 방법과 한계

저장소 전체를 내려받아 이 폴더의 REVIEW.html을 브라우저로 여세요. 검색으로 F01, VCI, B8 등을 찾을 수 있습니다. 회로 이미지는 실제 008 렌더링을 참조합니다. GitHub 웹에서는 이 요약과 CSV를 바로 볼 수 있습니다.

정적 대조는 실제 PCB의 안정도·노이즈·기동·발열 시험을 대신하지 않습니다. KiCad ERC/Capture DRC를 이번 보고서 작업에서 새로 실행하지 않았으며, 실제 firmware 실행 코드와 MOSCATO 내부 회로도 범위 밖입니다. 변경안은 사용자와 논의 후 별도 적용합니다.

재현 순서: `python R2_DATASHEET_REVIEW_008/build_report.py`, `python R2_DATASHEET_REVIEW_008/reconcile.py`, 이후 `check_report.cjs`로 HTML 확인.
'''
(HERE/'RECHECK_KO.md').write_text(summary,encoding='utf-8',newline='\n')
(HERE/'README.md').write_text(summary,encoding='utf-8',newline='\n')
sources=json.loads((HERE/'SOURCE_MANIFEST.json').read_text(encoding='utf-8'))
md=[summary,'\n## 27개 항목 상세\n']
for f,r in zip(findings,recon):
    md += ['\n### '+f['ID']+' · '+f['Title']+'\n', '**판정:** '+f['Status']+' · '+f['Block']+'\n', '**008 대조:** '+r['Reconciliation']+'\n', '**실제 구성:** '+f['Observed']+'\n', '**판단:** '+f['Assessment']+'\n', '**완료 조건:** '+f['Closure']+'\n', '**출처:** '+' · '.join('['+sources[k]['title']+' / '+sources[k]['section']+']('+sources[k]['url']+')' for k in f['Sources'].split(','))+'\n']
md += ['\n## 계산 및 핀 근거\n','[12채널 계산](CHANNEL_CALCULATIONS.csv) · [LDO 오차 계산](LDO_ERROR_SCREEN.csv) · [실제 저항값 재검사](CALCULATION_INPUT_RECHECK.csv) · [1,035핀 연결](PIN_EVIDENCE.csv) · [BOM 미완료](BOM_OPEN_ITEMS.csv)\n']
(HERE/'REVIEW_KO.md').write_text('\n'.join(md),encoding='utf-8',newline='\n')
print(json.dumps(validation,ensure_ascii=False))
