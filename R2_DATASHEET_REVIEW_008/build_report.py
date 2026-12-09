"""Read-only design review; writes exclusively within this report directory."""
import csv, json, hashlib, html, sys, shutil, urllib.request
from pathlib import Path
import xml.etree.ElementTree as ET

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'tools/r2'))
from build_capture_integrated import read, flatten
H=lambda x:html.escape(str(x),quote=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csvread(p):return list(csv.DictReader(p.open(encoding='utf-8-sig',newline='')))
def writecsv(name,rows):
    if not rows:return
    with (HERE/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def table(headers,rows):
    return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+H(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+H(x)+'</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table></div>'
pkg=ROOT/'R2_CAPTURE_FINAL_008'
base=ROOT/'R2_CAPTURE_CONSOLIDATED_005'
tracked=[p for d in ['R2_REPAIRED_008','R2_CAPTURE_CONSOLIDATED_005','R2_CAPTURE_FINAL_008'] for p in (ROOT/d).rglob('*') if p.is_file()]
before={p.relative_to(ROOT).as_posix():sha(p) for p in tracked}
edif=pkg/'R2_ALL_FINAL_008.edf'
assert sha(edif)=='47b9a0c0736c55587e63cbf2003dead610f9ce642d5d7cc3ef8678b59954a707'
xml=ET.parse(base/'checks/NATIVE_REFERENCE_NETLIST.xml')
native={(n.attrib['ref'],n.attrib['pin']):net.attrib['name'] for net in xml.findall('.//nets/net') for n in net.findall('node')}
power=csvread(pkg/'checks/POWER_SYMBOLS.csv')
virtual={(p['Instance'],'1'):p['Net'] for p in power}
pins,props,pages=flatten(read(edif.read_text(encoding='ascii')),{**native,**virtual})
pins=[p for p in pins if (p['Reference'],p['Pin']) in native]
props={r:p for r,p in props.items() if r in {ref for ref,pin in native} or r.startswith(('H150','LOGO150'))}
basepins,baseprops,basepages=flatten(read((base/'R2_ALL_CONSOLIDATED.edf').read_text(encoding='ascii')),native)
assert pins==basepins and props==baseprops and pages==basepages
assert len(virtual)==214 and set(virtual.values())=={'GND','GND_F','USB_GND'}
assert 'R2_POWER_PWR_RTN' not in edif.read_text(encoding='ascii')

parts=csvread(pkg/'checks/ALL_PART_PROPERTIES.csv'); byref={p['Reference']:p for p in parts}
assert len(parts)==379 and len(pins)==1035 and pages==13
nativeparts={c.attrib['ref']:c for c in xml.findall('.//components/comp')}
for p in parts:
    fields={n.attrib['name']:n.text or '' for n in nativeparts[p['Reference']].findall('./fields/field')}
    assert nativeparts[p['Reference']].findtext('value')==p['Value']
    for field in ['Population','MPN','Footprint']:assert fields.get(field,'')==p[field],(p['Reference'],field,'native')
    for field in ['Value','Population','MPN','Footprint']:
        # Capture export deliberately omits non-ASCII source properties.
        key='SourceFootprint' if field=='Footprint' else field
        if p[field].isascii():assert props[p['Reference']][key]==p[field],(p['Reference'],field)
pinmap={(p['Reference'],p['Pin']):p['ResolvedNet'] for p in pins}
fw=json.loads((ROOT/'R2_REPAIRED_008/firmware_definitions.json').read_text(encoding='utf-8'))['channels']
contract=json.loads((ROOT/'R2_REPAIRED_008/source_contract.json').read_text(encoding='utf-8'))
names={(p['ref'],str(n['number'])):n['name'] for p in contract['components'] for n in p['pins']}
sources={}
sourcefolder=HERE/'sources';sourcefolder.mkdir(exist_ok=True)
specs=[
('tps2660','TPS2660 / SLVSDG2G','https://www.ti.com/lit/ds/symlink/tps2660.pdf','R2_BLOCK_GUIDE/tps2660.pdf','§6, §7.5, §9.3, application/layout'),
('tps62130a','TPS6213x / SLVSAG7F','https://www.ti.com/lit/ds/symlink/tps62130a.pdf','R2_BLOCK_GUIDE/sources/tps62130a.pdf','§9.2.2, Table 9-2, layout'),
('tps7a90','TPS7A90 / SBVS324B','https://www.ti.com/lit/ds/symlink/tps7a90.pdf','R2_BLOCK_GUIDE/sources/tps7a90.pdf','§5.3/5.5, §6.3.6, §7.1.1–7.1.3'),
('ina228','INA228 / SLYS021A','https://www.ti.com/lit/ds/symlink/ina228.pdf','R2_BLOCK_GUIDE/sources/ina228.pdf','p.2–5, §7.3, §7.6, §8.1.4, §10'),
('iso1641','ISO164x / SLLSFC2D','https://www.ti.com/lit/ds/symlink/iso1641.pdf','R2_BLOCK_GUIDE/sources/iso1641.pdf','Table 5-1, §6, §8–10'),
('tps7a16','TPS7A16 / SBVS171F','https://www.ti.com/lit/ds/symlink/tps7a16.pdf','R2_BLOCK_GUIDE/sources/tps7a16.pdf','pin functions, §7, §8–10'),
('rfm','RECOM RFM / Rev.0/2018','https://recom-power.com/pdf/Econoline/RFM.pdf','R2_BLOCK_GUIDE/sources/rfm.pdf','p.1–4'),
('sn74axc2t45','SN74AXC2T45 / Rev.D','https://www.ti.com/lit/ds/symlink/sn74axc2t45.pdf','R2_BLOCK_GUIDE/sources/sn74axc2t45.pdf','pin functions, Ioff / VCC isolation, direction table'),
('tpd2eusb30','TPD2EUSB30 / SLVSAC2G','https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf','R2_BLOCK_GUIDE/sources/tpd2eusb30.pdf','p.3 pin table; application/layout'),
('tpd1e10b06','TPD1E10B06','https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf','R2_BLOCK_GUIDE/sources/tpd1e10b06.pdf','pin table; electrical/application'),
('pj102','Same Sky PJ-102AH','https://www.sameskydevices.com/product/resource/pj-102ah.pdf','R2_BLOCK_GUIDE/pj-102ah.pdf','mechanical/pin drawing'),
('adum4160','ADuM4160 / Rev.E','https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf',None,'p.9 pin table; p.12 power supply/layout'),
('stm32','STM32F072x8/xB / DS9826 Rev.6','https://www.st.com/resource/en/datasheet/stm32f072c8.pdf',None,'pinout, supply/USB, HSE oscillator'),
('yageo','YAGEO RT / V.17','https://yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L',None,'p.2 ordering; p.5–6 ratings/derating'),
('coilcraft','Coilcraft XFL4020','https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xfl/xfl4020/',None,'XFL4020-222MEC row; manufacturer web table'),
]
for key,title,url,local,section in specs:
    dest=sourcefolder/(key+'.pdf');status='008 검토에서 제조사 웹 원문 재확인; 로컬 PDF 없음'
    if local:shutil.copyfile(ROOT/local,dest);status='기존 보관 PDF 대조'
    elif False: # Offline reproducible review; web-only sources recorded separately
        try:
            data=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read()
            if data.startswith(b'%PDF'):dest.write_bytes(data)
        except Exception:pass
    if dest.exists():status+=' / PDF 보관';digest=sha(dest)
    else:digest=None
    sources[key]=dict(title=title,url=url,section=section,status=status,sha256=digest,local='sources/'+dest.name if dest.exists() else None)
def cite(keys):
    return ' · '.join('<a href="'+H(sources[k]['url'])+'" target="_blank" rel="noopener">'+H(sources[k]['title'])+'</a> ('+H(sources[k]['section'])+')' for k in keys.split(',') if k)

# Reconciled against 008 physical pins/properties; no electrical changes.
# Each finding is an engineering conclusion with explicit closure criteria, not an edit instruction.
findings=[]
def finding(id,status,block,title,observed,assessment,action,keys):
    findings.append(dict(ID=id,Status=status,Block=block,Title=title,Observed=observed,Assessment=assessment,Closure=action,Sources=keys))
finding('F01','우선 논의','B7 / DIG','DIG ALERT 문턱과 정상 전류의 불일치',
 'firmware_definitions.json: U700, R507=20Ω, ADCRANGE=0, SOVL=400, DIAG_ALRT_CONTROL=0. 실제 ALERT는 U1100 PA0로 연결된다.',
 '400×5µV/20Ω=100µA. 정상 1.5–3mA보다 낮다. 이 설정을 실제 펌웨어가 쓰면 정상 상태에서도 over-limit를 검출한다. ADC full-scale 8.192mA와 ALERT 문턱은 별개이다. 실제 실행 펌웨어의 적용 여부·차단 동작은 미확인이다.',
 '알람 목적(활동 검출/과전류 차단)과 정상 피크를 먼저 확정하고 문턱·지연·래치/해제 정책을 합의. 펌웨어 정의와 실행 코드의 일치 증거 필요. 이번에는 변경하지 않음.','ina228')
finding('F02','제작 전 보류','전체','구매 MPN 및 물리 풋프린트 미완성',
 'EDIF 부품 속성에 빈 Footprint와 “확인 필요” MPN이 남아 있다. U900은 MOSCATO_PLACEHOLDER. 상세 목록은 BOM 미완료 표/CSV에 포함.',
 '논리 핀 검증은 패드 번호·패키지·land pattern 검증을 대신하지 않는다. 특히 2단자 실물 션트의 논리 4핀(1/3, 2/4)은 해당 pad/net-tie 구현이 필요하다.',
 '외주 발주 전에 구매품별 MPN–심볼 핀–실물 패드–PCB 풋프린트 대조표 확정. MOSCATO는 사용자가 사내에서 검토하고 공개 보고서에는 인터페이스 확인 결과만 전달.','yageo')
finding('F03','조건부','B4 / B5 / B6','LDO 큰 피드백 저항의 오차 예산',
 '모든 TPS7A90 하단 저항은 150kΩ. 상단은 CTRL 468.75kΩ, DIG 82.5kΩ, VDDI/SYS 187.499kΩ, VCI 412.499kΩ, IO 75kΩ.',
 '분압 전류는 약5.33µA. IFB를 ±100nA로 잡는 보수적 선별 계산에서 상단 저항×IFB 만큼 전압 오차가 생긴다. VCI 약±41.25mV, CTRL 약±46.88mV. 이는 IC 정확도·저항 공차·배선 강하와 별도이며 실제 3.3V 입력에서 이 오차가 반드시 발생한다는 뜻은 아니다(데이터시트 IFB 시험조건 VIN=6.5V).',
 'DUT 각 rail 허용 전압을 확정한 뒤 현 값 유지 가능 여부 판단. 전압 오차를 줄여야 할 때만 분압 저항 축소를 논의. 허락 없이 값 변경하지 않음.','tps7a90')
finding('F04','조건부','B2–B6 / B8','명목 커패시턴스와 실제 구매품을 구분',
 'Buck 출력은 22µF×2. LDO 로컬 출력도 22µF×2. B5/B6 입력은 10µF+100nF이며 BOM에서 DC bias 포함 유효≥5µF를 요구한다. 다수 capacitor MPN 미확정.',
 'TPS7A90 §7.1.3는 명목 권장값에 50% derating을 반영한다고 명시한다. 따라서 입력 10µF 하나를 즉시 “미달”로 판정하지 않는다. 실제 DC bias/온도/공차 곡선과 기존 유효용량 조건 충족 여부는 미확인이다.',
 '입출력 전압별 유효용량 곡선과 온도·정격을 구매품으로 증빙. 션트 뒤 DUT 2.2/4.7µF는 로컬 안정화 capacitor와 분리하여 확인.','tps7a90,tps62130a,tps7a16')
finding('F05','조건부','B1','입력 OVP와 후단 Buck의 과도 내압 협조',
 'U100 TPS26600, R100=110k/R101=4.99k/R102=10k; D100=SMBJ18CA. 후단 U200/U300 TPS62130A.',
 '비교기 typ 1.19V 기준 UVLO 상승 약9.922V, OVP 상승 약14.874V. 약10/15V 표기는 설계 목표 근사치다. 정상 12V 경로는 성립하나 OVP 지연 중 과도전압은 별개이며 입력 TVS만으로 후단을 17V 이하로 유지한다고 단정할 수 없다.',
 '사용 어댑터 최대 전압·케이블·허용 surge를 정하고 OVP 최대 문턱+지연, TVS 실물 clamp 및 후단 입력 내압을 함께 확인. 정상 12V 전용인지 사용조건도 문서화.','tps2660,tps62130a')
finding('F06','구성 확인','B1','RTN·SHDN·FLT·잭 연결',
 '008의 RTN/EP는 PWR_RTN 배선+라벨이고 접지 심볼은 없음. GND는 별도 시스템 GND 심볼. SHDN·IMON은 NC. FLT는 10kΩ로 CTRL_3V3 pull-up. J100 1=RAW, 2=GND, 3=NC. R103=8.06kΩ로 nominal current limit 약1.49A, C101=100nF로 출력 slew 제어.',
 'RTN과 GND의 구분 및 SHDN default-on 의도는 TPS26600 방식과 부합한다. FLT는 MCU 논리 도메인으로 읽는다. J100 switch pin은 별도 전원 스위치 제어 신호가 아니라 잭 접점이며 미사용이다.',
 'RTN을 PCB에서 임의 GND plane에 합치지 않음. PJ-102AH 실물 핀/실장 방향 및 전원 plug 극성은 외주 풋프린트 승인 때 재확인.','tps2660,pj102')
finding('F07','조건부','B2 / B3','Buck 전압·LC·소프트스타트',
 'U200: (523k+2k)/100k→5.000V. U300: (374k+1k)/100k→3.800V. L200/L300=2.2µH XFL4020-222MEC, Cout 명목44µF, CSS=3.3nF. FSW/DEF=GND, VOS=출력.',
 '분압과 VOS 연결 의도는 일치한다. LC는 Table9-2의 2.2µH/47µF 인접 조합이나 44µF를 제조사 명시값 그대로 검증 완료한 것으로 보지 않는다. 인덕터는 10% L 저하 전류3.1A로, 정격출력3A에 ripple을 더한 경우까지 무조건 여유 있다고 할 수 없다.',
 '실제 최대 부하·입력전압·L 최소값·f 최소값으로 peak current 산정 후 L saturation/발열 비교. 동시 기동·단락 상태와 출력 capacitor 실물 조건 포함.','tps62130a,coilcraft')
finding('F08','구성 확인','B3','R305 방전 부하 및 PG 해석',
 'VBAT R305=1kΩ. PG는 10kΩ CTRL_3V3 pull-up. EN_VBAT은 100kΩ pull-down.',
 'R305는 3.8V에서 약3.8mA,14.44mW를 소비하는 상시 부하/방전 경로이다. DUT 측정 경로 밖의 소비다. PG high는 정밀 전압 측정값이나 모든 부하 안정화 완료 보증이 아니다.',
 '전체 전력 예산에 3.8mA 포함. 기동/꺼짐 시 PG와 EN 상태를 펌웨어 순서표에 기록.','tps62130a')
finding('F09','구성 확인','B5','DIG·VDDI·VCI는 SRC feedback',
 'R506/R526/R546 FIT; R505/R525/R545 DNP. 출력 44µF는 SRC 측. nominal DUT는 DIG 1.18–1.21V, VDDI 1.79V, VCI 2.985V(사용자 평균 부하 기준).',
 '션트 이후 전압을 보상하는 remote loop가 아니라 로컬 feedback이다. 승인된 구성과 일치한다. DIG 최대 평균부하에서 nominal60mV 강하는 허용100mV 이내지만 오차·배선·피크를 더해야 한다.',
 '아래 오차 표로 허용범위 확인. FB jumper 양쪽 동시 실장 금지: 션트를 우회하는 경로가 생길 수 있다. 기존 remote-sense 설명이 남은 문서는 다음 문서 정리 시 갱신.','tps7a90')
finding('F10','조건부','B4 / B6','CTRL_3V3의 합산 부하와 발열',
 'U400: AUX5V→CTRL3V3. 이 rail은 MCU, 양전압 INA 10개, USB 절연기 board side, 다수 LDO의 입력을 함께 공급한다.',
 '500mA라는 IC 출력 정격만으로 전체 전력 예산을 닫을 수 없다. 예를 들어 100mA 전달 시 (5−3.3)×0.1=0.17W, 300mA이면0.51W(자체소모 제외). MOSCATO SYS/IO 부하가 미확정이다.',
 '정상·동시 startup·단락별 부하표 작성, ambient와 실제 구리면적/thermal via로 온도 산정. EP 접속과 열 설계는 PCB 검토에 남김.','tps7a90,stm32,ina228,adum4160')
finding('F11','조건부','B5 / B7','평균 전류·션트 강하·정확도',
 '12개 채널의 Rshunt와 펌웨어 SHUNT_CAL/CURRENT_LSB를 대조했다. 계산표에 range, 예상 강하, offset 환산을 기재.',
 '수십µA를 3.01Ω으로 측정하면 1µV offset만으로 약0.332µA 오차, 10µA 기준3.32%이다. 작은 ADC LSB가 정확도를 보증하지 않는다. near-zero는 음/양 잔여값이 나올 수 있으며 0으로 강제 보정하면 평균이 편향될 수 있다.',
 '채널별 허용 절대오차(nA/µA)·상대오차·온도 범위를 합의. 보정 가능성 및 zero 측정 방법 결정. averaging은 offset 제거가 아님.','ina228,yageo')
finding('F12','조건부','B7 / B8','입력 RC 필터는 현재 실장되지 않음',
 'IN± 직렬 저항은0Ω, 차동 capacitor1nF는DNP. 공급 bypass100nF+1µF는 별도로 실장.',
 '필터 미실장 자체를 datasheet 위반으로 판정하지 않는다. 다만 Buck/MOSCATO 스위칭과 aliasing 억제 효과는 미입증. 0Ω를 유지하고1nF만 실장해 원하는 RC 차단주파수를 확보했다고 할 수 없다.',
 '배선·노이즈 조건 및 허용 응답시간을 정한 뒤 TI §8.1.4를 기준으로 R/C 쌍을 논의. 변경 시 입력 오차·과도응답 재계산. 현재 DNP 유지.','ina228')
finding('F13','우선 논의','B7 / firmware','VBUS 값은 현재 측정 모드에서 갱신되지 않음',
 '모든 채널 ADC_CONFIG 상위 MODE=0xA. DIG 0xAB28, 나머지0xABE8. 모두 shunt-only continuous, AVG=1.',
 '현재 설정에서 shunt current는 측정되지만 bus voltage/temperature의 최신값을 가정하면 안 된다. POWER/ENERGY를 실제 DUT 전력으로 바로 표시하는 것도 부적절하다. 양전압 VBUS 물리 연결은 DUT가 아니라 SRC이다.',
 '전류 전용 운용인지 전압·전력 표시도 필요한지 합의. 전압 측정을 추가하면 변환주기가 바뀌므로 평균·알람 timing도 다시 검토.','ina228')
finding('F14','조건부','B7 / firmware','평균 구간과 CHARGE 처리 구현은 별도 확인',
 'DIG shunt 변환540µs, 나머지4120µs, AVG1. 측정 구간은 전원 안정화 후부터 shutdown 전까지이며 sleep↔active는 포함.',
 'CHARGE 기반 평균은 (Q종료−Q시작)/실제 경과시간으로 정의할 수 있으나 실제 코드 확인은 수행하지 않았다. 서로 다른 IC/MCU 시계, read 시점, rollover 및 누락을 처리해야 한다. triggered mode의 accumulation을 이용하면 안 된다.',
 '구간 진입 조건과 시간기준, signed40-bit, overflow, reset/read 원자성, 새 변환 확인을 명세. 단순 100ms 대기만을 안정화 보증으로 사용하지 않음.','ina228')
finding('F15','조건부','B5 / B7','DUT capacitor와 측정 전류의 의미',
 'DUT VCI capacitance는2.2µF 또는4.7µF로 미확정. 로컬 SRC에는44µF가 있다.',
 '션트 전류에는 DUT 소비와 션트 뒤 capacitor의 순충전 전류가 합쳐진다. 평균 오차항은 C×(V끝−V시작)/T. VCI4.7µF, ΔV10mV, T1s 예시는47nA이며 전체 오차 보증값이 아니다. sleep/active 끝점 상태가 다르면 이 항이 남는다.',
 '실제 DUT capacitor·전압 변화·평균 window를 확인. startup/shutdown은 평균에서 제외하되 전기적 내압/발열 검토에서는 제외하지 않음.','ina228,tps7a90')
finding('F16','조건부','B7','INA 입력 임피던스가 만드는 추가 측정 항',
 '입력 필터0Ω이며 INA 차동 입력은 이상적인 무한 임피던스가 아니다. VCI 션트는100Ω.',
 'datasheet typical 차동92kΩ를 단순 병렬 경로로 보면 VCI 전류 분배 차이는 약100/(92000+100)=0.1086%. 이는 typical 모델을 이용한 선별값으로 보증 한계가 아니다. VBUS가 SRC에 연결되어 VBUS 부하가 DUT 션트 이후로 직접 더해지는 구조는 피했다.',
 '절대 정확도 목표가0.1%급이면 이 항과 입력 bias·누설·션트 공차를 함께 포함. 필요하면 실물 보정 또는 제조사 확인을 논의.','ina228')
finding('F17','조건부','B7 / B8','I²C pull-up과 PCB 용량',
 'I2C1 및 I2C2 양쪽 도메인 pull-up은2.2kΩ. U830 side1=MCU, side2=floating. INA 주소는 bus1 0x40–49, bus2 0x40–41로 중복 충돌 없음.',
 '3.3V/2.2k≈1.5mA pull-up 전류. RC 근사 상승시간0.8473RC는100pF에서186ns,400pF에서746ns. ISO1641 side1 용량한도80pF를 별도로 지켜야 한다. I²C1에는10개 INA가 붙어 배선 용량을 무시할 수 없다.',
 '실제 bus속도와 trace/핀/connector 용량, VOL/VIL 여유를 확인. ISO1641 SCL은MCU→INA 단방향이므로 향후 clock-stretching slave 추가 시 재검토.','iso1641,ina228,stm32')
finding('F18','구성 확인','B8','VGL floating 기준과 polling 유지',
 'NT800은GND_F=VGL_SRC. U820/U840 VS=F_3V3, GND=GND_F, IN+=SNS_DUT, IN−=SNS_SRC, VBUS=system GND. ALERT pull-up은floating 내부에만 존재.',
 '음전원 rail을 local reference로 옮겨 읽는 구성이다. VGL 전류 방향과 positive shunt voltage 의도가 일치하며 VGL1/2 polling은 승인된 방식을 유지한다.',
 'GND_F를 system/USB GND와 임의 연결하지 않음. 계측기 접지·케이블·외주 test jig도 도메인 분리. 실제 VGL 전압·과도는 공통모드/차동 범위로 별도 확인.','ina228,iso1641')
finding('F19','조건부','B8','RFM 경부하 사양·floating LDO',
 'RFM0505S→RAW_5V_F→TPS7A1633→F_3V3. R800220Ω, 요구정격≥0.5W. RAW/F_3V3 각각22µF+100nF.',
 'R800은5V에서22.73mA(정격출력200mA의11.36%),113.6mW. 4.75V 출력 가정에서도21.59mA로 nominal10% 부하 이상이다. RFM p.1의 최소 부하는0%이며 Note3는10% 미만에서 동작은 가능하지만 일부 사양을 충족하지 않을 수 있다고 설명한다. ≥0.5W 지시는 합리적이나 구매 MPN 미확정. 무부하 5V 정전압 모듈로 취급하면 안 된다.',
 '입력±10% 범위·부하별 출력 envelope·최대 RAW 전압에서 R800 전력과U810 발열 확인. RECOM isolation은 보드 전체 안전절연 인증을 의미하지 않음.','rfm,tps7a16')
finding('F20','제작 전 보류','B9 / B7 / B8','MOSCATO 공개 placeholder와 고전압 rail 조건',
 'U900 실제 application/패드/레일 설정/정격은 공개본에 없다. AVDDH/VGH/VGL 정확한 최대 전압·inrush 미확정.',
 '회사 보안 범위를 존중하여 내부 설계 검토는 제외한다. 하지만 그 출력 조건 없이는3.01Ω 션트의 단락 전력과 INA 입력 과도 한계를 닫을 수 없다. 예를 들어10V를3.01Ω에 그대로 인가하는 가정은33.2W로, 정상 µA 부하와 다른 문제다.',
 '사내 확인자는 rail별 최대전압·current limit·startup·단락응답·접지·pinout 확인 결과만 제공. 값과 duration에 기반한 션트 energy/정격 검토 후 제작 승인.','ina228,yageo')
finding('F21','조건부','B5 / B7','션트 단락 정격은 채널별로 판단',
 'DIG/VDDI20Ω 1W(7W코드), VCI100Ω 0.25W. SRC feedback 기준 nominal 정적단락은 DIG76.88mW, VDDI162mW, VCI90mW.',
 '계산은Vsrc²/R, 이상적정전압 단일고장 조건이다. YAGEO RT2512는70°C 이후125°C까지 derating하므로85°C의1W허용치는 약0.727W. 부품 구매코드 확인과 냉각조건이 필요하며 외부 역급전/다중 단락/과도는 이 계산으로 보증하지 않는다.',
 '레이아웃 온도·실제 MPN·고장 지속시간을 확인. INA ALERT+MCU는 하드웨어 fast current limiter와 동일하지 않음.','yageo,ina228')
finding('F22','조건부','B6 / B13 / B14','RESET·EN의 전원 순서와 역급전',
 'U1300 VCCA=CTRL3V3, VCCB=SYS1V8, DIR=CTRL3V3. 출력47Ω 및10kΩ pull-down, 입력10kΩ pull-down.',
 'A→B 논리 방향과3.3↔1.8V 도메인은 일치한다. 그러나 translator 두 전원이 살아 있고 DUT 일부 rail만 꺼진 경우, 수신 pin의 보호 diode 역급전 가능성은 translator Ioff 기능만으로 닫히지 않는다.',
 'DUT RESET/EN input absmax와 rail-off 허용조건, SYS/DIG/IO 순서 확정. MCU reset 및 USB-only 상태도 포함. 회로 변경안은 이후 합의.','sn74axc2t45,stm32')
finding('F23','조건부','B11','MCU 전원·발진·USB clock',
 'U1100 VDD/VDDIO2/VBAT=CTRL3V3, VDDA는0Ω feed 및1µF+100nF. Y1100 ABM3B8MHz CL10pF, 양쪽12pF, 직렬0Ω. NRST10k+100nF, BOOT0 10k pull-down.',
 '전원/기본 reset 구성은 의도와 일치한다. crystal load는12pF 직렬=6pF+기생용량이며 CL10pF에는약4pF 기생을 가정한다. 보드가 없으므로 실제 load·ESR/drive·기동여유 및USB48MHz clock 설정은 미검증.',
 'Abracon 제조사 원문과 STM32 oscillator 설계 조건을 실제 crystal code로 대조하고 PCB 기생 추정·clock tree 명세 확보. 외주에 crystal 근접/return/배선 지침 전달.','stm32')
finding('F24','구성 확인','B12','ADuM4160의 3.3V bypass와 USB FS',
 'U1200 VBUS1=USB5V, VDD1=bypass rail; VBUS2와VDD2는CTRL3V3. SPU/SPD high, PIN=USB_ATTACH_3V3(100k pull-down). 신호 양측24Ω.',
 'VBUS2/VDD2를3.3V에 함께 연결하는 방식은ADI p.9/12의 regulator bypass 방식으로 타당하다. 12Mbps full-speed 용도이며480Mbps high-speed용이 아니다. default PIN low 의도도 타당하다.',
 'MCU USB attach 시점과 disconnect/reset 처리, 양측 전원독립 조건, 실제 Capture pin mapping·PCB차동배선은 최종 확인 필요.','adum4160,stm32')
finding('F25','조건부','B12','USB connector·ESD·GND 분리',
 'J1200USB4105-GF-A: CC1/2 각5.1kΩ, A6/B6 DP 공통, A7/B7 DM 공통. U1201 TPD2EUSB30 pin1/2=data, pin3=USB_GND. Shield는0Ω로USB_GND.',
 '논리 신호/ESD pin 연결은 부합한다. USB_GND와system GND의 의도적 절연을 유지해야 한다. connector footprint 이름이 채워져 있어도 최신 GCT drawing/실물/패드 대조가 완료된 것은 아니다.',
 'USB4105 실제발주 suffix와 stake/홀치수, pin번호를 승인. ESD는 connector 근접과 짧은return 경로가 중요하며 부품ESD정격을 완제품 인증으로 확대하지 않음.','tpd2eusb30,tpd1e10b06,adum4160')
finding('F26','조건부','B10 / B14 / B15','DUT connector·test point·LED의 제조 인계',
 '12채널 DUT 출력과SRC/SNS test point가 유지된다. P12는 connector 및test point75개 부품. PWR_FLAG는KiCad ERC용 가상전원 표식으로 실장부품 아님.',
 'test point 존재만으로 검사 가능성이 확보되지 않는다. 실물 connector 방향·mating harness·DUT pinout과 신호별 최대전압이 필요하다. probe로 floating GND를 단락하면 회로 조건이 달라진다.',
 '외주에서 net별 연속성/단락 검사와 전원 off 저항 측정 결과를 제공하도록 항목화. LED는부품 Vf/정격/극성을 구매MPN 기준으로 확인. DUT 회사자료 없이는 최종승인 보류.','stm32')
finding('F27','제작 전 보류','전체 / PCB','PCB layout 검토 및 최종 Capture DRC 증거',
 '이번 검토는Capture008 EDIF와native netlist/속성 기준. 12페이지 drawn-wire 및50mil 정렬을 다시 검사했지만 실제008 Capture DSN 재export/DRC와 제작 PCB는 입력자료에없다.',
 'Kelvin pickup, switching loop, ground domains, feedback return, exposed pad, creepage, USB differential routing는논리넷리스트만으로합격시킬수없다. 문서검토를완료해도동작을100%보증하지않는다.',
 '외주 layout 제출 후 Gerber 전 단계에 schematic/netlist 대조와 중요배선 review를계약범위에포함. 시제품측정이어려우면최소제조검사성적서와독립설계검토확보.','tps62130a,tps7a90,ina228,iso1641,adum4160')

ct=[50,84,150,280,540,1052,2074,4120];av=[1,4,16,64,128,256,512,1024]
active={'U700':(1500,3000),'U710':(500,500),'U720':(150,150),'U730':(400,400),'U740':(5000,7000),'U750':(None,None),'U760':(400,400),'U770':(None,None),'U780':(200,200),'U790':(300,300),'U820':(None,None),'U840':(100,200)}
channels=[]
addrsel={'GND':0,'CTRL_3V3':1,'I2C1_SDA':2,'I2C1_SCL':3,'GND_F':0,'F_3V3':1}
for c in fw:
    ref=c['ref'];r=c['R_ohm'];cfg=c['ADC_CONFIG'];cal=13107.2*1e6*c['CURRENT_LSB_A']*r*(4 if c['ADCRANGE'] else 1)
    assert abs(cal-c['SHUNT_CAL'])<.01
    a1=pinmap[ref,'1'];a0=pinmap[ref,'2'];assert 0x40+4*addrsel[a1]+addrsel[a0]==c['address_7bit']
    low,high=active[ref];drop='미확정(수십µA)' if low is None else f'{low*r/1000:.3f}–{high*r/1000:.3f}'
    channels.append(dict(Ref=ref,Rail=c['rail'],Bus=c['bus'],Address=hex(c['address_7bit']),Shunt=c['shunt_ref'],R_ohm=r,Normal_uA='수십(정확값 미확정)' if low is None else f'{low}–{high}',Drop_mV=drop,FS_mA=round(.16384/r*1000,6),Offset_uA_at_1uV=round(1/r,6),ADC_CONFIG=hex(cfg),Shunt_CT_us=ct[(cfg>>6)&7],AVG=av[cfg&7],SOVL=c['SOVL'],SOVL_uA=round(c['SOVL']*5/r,4),CalibrationMatch=True))
assert len(channels)==12 and len({(r['Bus'],r['Address']) for r in channels})==12
ldos=[]
for name,ref,top,bot,load,shunt in [('CTRL','U400',468750,150000,0,0),('DIG','U500',82500,150000,.003,20),('VDDI','U520',187499,150000,.0005,20),('VCI','U540',412499,150000,.00015,100),('IO','U600',75000,150000,0,0),('SYS','U620',187499,150000,0,0)]:
    nom=.8*(1+top/bot);low=.8*.99*(1+(top*.999)/(bot*1.001))-100e-9*top*1.001-load*shunt*1.001;high=.8*1.01*(1+top*1.001/(bot*.999))+100e-9*top*1.001-load*shunt*.999
    ldos.append(dict(Rail=name,Ref=ref,Rtop_ohm=top,Rbottom_ohm=bot,Nominal_SRC_V=round(nom,6),IFB_screen_mV=round(top*100e-9*1000,4),Assumed_Load_A=load,Nominal_DUT_V=round(nom-load*shunt,6),Screen_Low_V=round(low,6),Screen_High_V=round(high,6)))
incomplete=[]
for p in parts:
    issues=[]
    if p['Population'] in ['FIT','PLACEHOLDER']:
        if not p['Footprint']:issues.append('풋프린트 미지정')
        if not p['MPN'] or '확인 필요' in p['MPN'] or p['MPN']=='USER_PROVIDED':issues.append('MPN미확정')
        if p['Population']=='PLACEHOLDER':issues.append('placeholder')
    if issues:incomplete.append(dict(Reference=p['Reference'],Sheet=p['Sheet'],Value=p['Value'],MPN=p['MPN'],Footprint=p['Footprint'],Issue='; '.join(issues)))
writecsv('FINDINGS.csv',findings);writecsv('CHANNEL_CALCULATIONS.csv',channels);writecsv('LDO_ERROR_SCREEN.csv',ldos);writecsv('BOM_OPEN_ITEMS.csv',incomplete)
pinrows=[dict(Reference=p['Reference'],Value=byref[p['Reference']]['Value'],Pin=p['Pin'],ContractPinName=names.get((p['Reference'],p['Pin']),''),ActualEDIFNet=p['ResolvedNet'],Scope='실제 EDIF 연결 추출; 모든 핀의 데이터시트 적합성 인증 아님') for p in pins]
writecsv('PIN_EVIDENCE.csv',pinrows)
writecsv('BOM_SNAPSHOT.csv',parts)
(HERE/'SOURCE_MANIFEST.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2),encoding='utf-8')

page_map=csvread(base/'checks/PAGE_MAP.csv')
content=[]
content.append('<section id="delta"><h2>005 → 008 재대조 결과</h2><p>008 EDIF를 직접 다시 읽어 1,035개 실물 핀과 379개 부품 속성을 005 및 native 기준과 비교했습니다. 전기적 차이 0건입니다. 추가된 214개 전원 심볼은 실물 BOM에서 제외했습니다. PWR_RTN은 라벨 전용이며 GND/GND_F/USB_GND는 서로 분리됩니다.</p><p>27개 기존 항목의 설계 판정은 유지됩니다. F06의 PWR_RTN 표시 혼동은 수정됐지만 F27의 실제 Capture DRC/PCB 검증은 미완료입니다. 상세 재대조표와 출처 재확인 범위는 <a href="RECONCILIATION.csv">항목별 CSV</a>, <a href="RECHECK_KO.md">재대조 요약</a>에 있습니다.</p></section>')

content.append('<section id="summary"><p class="eyebrow">DESIGN REVIEW · CAPTURE 008 · 재대조</p><h1>데이터시트 기준<br>회로 설계 검토 보고서</h1><p class="lead">회로 연결·설정값·부품 적용 조건을 대조하고, 제작 전 남은 결정을 정리했습니다.</p><div class="verdict"><b>현재 판단: 제작 승인 보류</b><p>확인된 논리 연결과 동작 원리는 있으나, 아래 설정 불일치와 부품·PCB·DUT 조건 미확정을 닫아야 합니다. 이는 모든 회로가 잘못됐다는 판정이 아니라 현재 증거로 제조 발주 승인을 할 수 없다는 뜻입니다.</p></div><div class="cards"><div><strong>12</strong>측정 채널 유지</div><div><strong>379</strong>부품 속성 대조</div><div><strong>1,035</strong>EDIF 핀 연결 재대조</div><div><strong>27</strong>검토 항목</div></div><p><b>우선 확인:</b> F01 DIG ALERT 100µA 설정 · F03 LDO 오차 예산 · F02/F20 구매품·MOSCATO 확인 · F27 PCB 및 Capture 최종 증거.</p><p>회로·BOM·펌웨어 설정은 수정하지 않았습니다. 검토 대상은 <code>R2_CAPTURE_FINAL_008/R2_ALL_FINAL_008.edf</code>이며 native 기준은 <code>R2_REPAIRED_008</code>입니다.</p></section>')
content.append('<section id="scope"><h2>검토 범위와 판정 기준</h2><p>실제 EDIF의 계층 port 연결을 다시 풀어 native XML과 비교했습니다. Value/Population/MPN/Footprint는 native XML과 전체 대조했고, EDIF에 보존된 ASCII 속성도 비교했습니다. 한글 MPN 메모는 기존 Capture export에서 제외되므로 native 표를 근거로 사용합니다. 기존 ERC/그래픽 검증 이력은 참고 자료이며 이번에 KiCad ERC나 Capture DRC를 새로 실행한 것은 아닙니다.</p>'+table(['판정','의미'],[['구성 확인','표시한 항목의 연결·계산 의도 부합. 블록 전체의 무조건 합격 아님.'],['조건부','현재 값이 틀렸다고 단정하지 않으나 추가 조건/예산/물리 검토 필요.'],['우선 논의','현재 정의가 요구 조건과 충돌하거나 운용 결정이 필요. 변경은 미실행.'],['제작 전 보류','제조 발주 전에 반드시 자료/결정/검증을 완료해야 하는 항목.']])+'<p>평균 측정은 전원 안정화 이후부터 shutdown 이전까지. sleep≈0은 DUT가 거의 소비하지 않는 상태이고 전원 off가 아닙니다. VGL1/2 polling, 12채널, SRC feedback, DNP 상태를 유지합니다. MOSCATO 사내 회로는 제외하되 공개 인터페이스 의존성은 미해결로 남깁니다.</p><p>적용 데이터시트 판본은 아래 출처 목록에 고정합니다. 제조사 원문을 확보하지 못한 crystal/connector/범용 수동소자 구매품은 확인 완료로 표시하지 않습니다. 정밀 실험·SPICE 안정도 분석·PCB 검토·firmware 실행 검증은 이번 범위 밖입니다.</p></section>')
content.append('<section id="findings"><h2>검토 항목</h2><p>검색창에 부품 번호, 블록 또는 관심 항목을 입력하면 해당 카드만 남습니다.</p><input id="search" type="search" placeholder="예: VCI, F01, capacitor, B8" aria-label="검토 항목 검색"><div id="finding-list">')
for f in findings:
    f['Observed'] += ' [008 재대조: 해당 실제 핀 연결·부품 속성은 005와 동일. 기존 판단 유지; 008 표시 변경을 전기적 문제 해결로 간주하지 않음.]'
    content.append('<article class="finding" id="'+f['ID']+'" data-search="'+H(' '.join(f.values()).lower())+'"><header><span class="badge '+('red' if f['Status'] in ['우선 논의','제작 전 보류'] else 'green' if f['Status']=='구성 확인' else 'amber')+'">'+H(f['Status'])+'</span><small>'+H(f['ID']+' · '+f['Block'])+'</small></header><h3>'+H(f['Title'])+'</h3><dl><dt>실제 구성 / 증거</dt><dd>'+H(f['Observed'])+'</dd><dt>판단 / 영향</dt><dd>'+H(f['Assessment'])+'</dd><dt>완료 조건 / 논의안</dt><dd>'+H(f['Closure'])+'</dd></dl><footer>'+cite(f['Sources'])+'</footer></article>')
content.append('</div><p id="no-results" hidden>검색 결과가 없습니다.</p></section>')
content.append('<section id="channels"><h2>12채널 전류 측정 계산</h2><p>전류는 사용자 제공 평균값. “수십µA”를 임의의 단일 전류로 바꾸지 않았습니다. 강하=I×R, 범위=163.84mV/R, offset 환산=1µV/R. offset 열은 INA의 해당 데이터시트 조건을 사용한 한 가지 오차 성분이며 전체 정확도는 아닙니다.</p>'+table(['Ref / rail','Bus / addr','션트 Ω','평균 µA','강하 mV','FS mA','1µV 환산 µA','변환 µs'],[[c['Ref']+' / '+c['Rail'],str(c['Bus'])+' / '+c['Address'],c['R_ohm'],c['Normal_uA'],c['Drop_mV'],c['FS_mA'],c['Offset_uA_at_1uV'],c['Shunt_CT_us']] for c in channels])+'<p>12개 SHUNT_CAL 계산과 핀 스트랩 주소가 펌웨어 정의와 일치했습니다. AVG=1이며 변환주기는 명목값으로 MCU polling 주기와 다릅니다. DIG SOVL=400만 별도 낮은 문턱이고 나머지SOVL=32767은 거의 full-scale 설정입니다. <a href="CHANNEL_CALCULATIONS.csv">상세 CSV</a></p><p>션트0.1% 공차, TCR, INA gain/offset drift, board leakage, differential loading, thermal EMF 및 시계/구간 오차는 추가 항목입니다. 예:3.01Ω에서10µA일 때 offset 3.32% + gain0.05% + shunt0.1%를 단순합하면약3.47%(상온 선별 계산, 완성 오차 예산 아님). near-zero에서는 상대% 대신 절대µA로 정의해야 합니다.</p></section>')
content.append('<section id="ldo"><h2>LDO 전압과 오차 선별 계산</h2><p>Vnom=0.8×(1+Rtop/Rbottom). 분압저항 각±0.1%, IC정확도±1%, |IFB|≤100nA, shunt±0.1%를 보수적으로 조합했습니다. IFB의 데이터시트 시험조건을 실제 모든 조건의 보증으로 확대하지 않습니다. TCR·dropout·과도·배선 강하 제외. IO/SYS/CTRL은 부하 강하를 넣지 않은 SRC 값입니다.</p>'+table(['Rail','Nom SRC V','IFB 기여 ±mV','부하 A','Nom DUT V','낮은 값 V','높은 값 V'],[[r['Rail'],r['Nominal_SRC_V'],r['IFB_screen_mV'],r['Assumed_Load_A'],r['Nominal_DUT_V'],r['Screen_Low_V'],r['Screen_High_V']] for r in ldos])+'<p>DIG3mA에서 낮은 선별값은 약1.158V로1.14V 하한에 약18mV만 남습니다. nominal 강하만으로 최종 합격시키지 않습니다. VCI는 상위 3.3V의 오차와 부하 강하도 고려해야 합니다. 현재 값 유지 또는 분압 저항 변경은 허용 전압 확인 후 논의합니다.</p><p>NR/SS100nF, SS_CTRL=GND에서0.8×100nF/6.2µA≈12.9ms는초기 ramp 근사치이며 마지막 settling 시간과 DUT 준비시간을 뜻하지 않습니다. PG high만으로 precision measurement를 시작하지 않습니다. <a href="LDO_ERROR_SCREEN.csv">계산 CSV</a></p></section>')
content.append('<section id="pages"><h2>페이지별 회로·부품·핀 근거</h2><p>회로 미리보기는 Capture008 실제 출력 EDIF의 렌더링입니다. 연결 표는 이번에 EDIF에서 다시 추출했습니다. 각 핀의 datasheet 적용성을 전부 인증한 표가 아니라 검토와 추적을 위한 실제 연결 근거입니다.</p>')
for pm in page_map:
    ss=pm['OriginalSheets'].split(';');pp=[p for p in parts if p['Sheet'] in ss];refs={p['Reference'] for p in pp}
    content.append('<details><summary>'+H(pm['Page']+' · '+pm['Title']+' · '+pm['OriginalSheets'])+'</summary><p><a href="../R2_CAPTURE_FINAL_008/reference/after/'+H(pm['Page'])+'.svg" target="_blank">통합 회로도 크게 열기</a></p><img loading="lazy" alt="'+H(pm['Title'])+'" src="../R2_CAPTURE_FINAL_008/reference/after/'+H(pm['Page'])+'.svg">'+table(['Ref','Value','실장','MPN','정격/기존 설계 메모'],[[p['Reference'],p['Value'],p['Population'],p['MPN'],p['Rating']+' / '+p['Note']] for p in pp])+'<details><summary>실제 핀 연결 펼치기</summary>'+table(['Ref','pin','계약 핀 이름','EDIF net'],[[p['Reference'],p['Pin'],p['ContractPinName'],p['ActualEDIFNet']] for p in pinrows if p['Reference'] in refs])+'</details></details>')
content.append('</section>')
content.append('<section id="bom"><h2>구매품·풋프린트 미완료 목록</h2><p>FIT/PLACEHOLDER 중 빈 풋프린트 또는 명시적 미확정 MPN을 자동 추출한 '+str(len(incomplete))+'개입니다. 목록에 없다는 것이 물리 footprint 검증 완료라는 뜻은 아닙니다. DNP/virtual 부품은 발주 미완료 집계에서 제외했습니다.</p><details><summary>전체 미완료 항목 펼치기</summary>'+table(['Ref','Sheet','Value','Issue','MPN','Footprint'],[[p[k] for k in ['Reference','Sheet','Value','Issue','MPN','Footprint']] for p in incomplete])+'</details><p><a href="BOM_OPEN_ITEMS.csv">미완료 CSV</a> · <a href="BOM_SNAPSHOT.csv">전체379개 BOM 스냅샷</a></p></section>')
content.append('<section id="decisions"><h2>회로를 바꾸기 전에 결정할 내용</h2>'+table(['우선순위','결정/확보할 사항','담당/완료 증거'],[['1','DIG ALERT의 목적 및 정상피크와 trip threshold','사용자+설계 검토 / 승인된 문턱 및 firmware 정의'],['2','각 rail 허용전압·최소 측정전류·허용 절대오차','사용자 / 요구사항 표'],['3','실제 capacitor·저항·connector·crystal MPN 확정','구매/설계 / 제조사 자료 및 풋프린트 대조'],['4','MOSCATO 최대 rail·기동·단락·DUT reset 전원조건','사내 확인자 / 공개 가능한 인터페이스 확인표'],['5','최종 Capture와 PCB 제조자료 일치 및 중요 layout 검토','외주+설계 / DSN netlist, DRC, layout 검토 회신'],['6','측정 window·charge 평균·오류 처리 구현','펌웨어 / 설정 readback 및 계산 검증 결과']])+'<p>시험 평가가 어려운 상황에서는 제조 전 설계 검토와 외주 검사 증거를 강화합니다. 문서만으로 닫을 수 없는 노이즈·과도·발진·USB 신호품질은 잔여 위험으로 명시하며, 검토 통과 문구로 가리지 않습니다. 이 보고서는 변경 승인서가 아니고 회로 수정은 별도 합의 후 진행합니다.</p></section>')
content.append('<section id="sources"><h2>제조사 출처와 검토 추적</h2><p>확보된 PDF 사본은 보고서의 sources 폴더에 보관하며 SHA256은 SOURCE_MANIFEST.json에 기록합니다. GCT 최신 도면·Abracon 원문 및 미정 수동소자 데이터시트는 확보 미완료 항목으로 남겼습니다.</p><ul>')
for k,s in sources.items():
    content.append('<li>'+cite(k)+(' · <a href="'+s['local']+'">보관 PDF</a>' if s['local'] else '')+'<small>'+H(s['status'])+'</small></li>')
content.append('</ul><p>기준 commit: <code>06169cd3c3f62ee769500ba90c659ba8fb7ad4bb</code><br>EDIF SHA256: <code>'+sha(edif)+'</code></p><p><a href="VALIDATION.json">이번 연결/속성/원본보존 검증 결과</a> · <a href="SOURCE_MANIFEST.json">출처 manifest</a> · <a href="FINDINGS.csv">검토 항목 CSV</a> · <a href="PIN_EVIDENCE.csv">1035핀 연결 CSV</a></p><p>기존 자료: <a href="../R2_CAPTURE_FINAL_008/checks/VALIDATION.json">Capture008 검증 이력</a> · <a href="../R2_CAPTURE_FINAL_008/COMPARE.html">회로 비교 뷰어</a>. 본문 제안은 적용되지 않았으며 원본의 stale 주석은 원본 보존을 위해 그대로 남아 있습니다.</p></section>')
nav=[('delta','008 재대조'),('summary','요약'),('scope','범위'),('findings','27개 검토 항목'),('channels','12채널 계산'),('ldo','LDO 오차'),('pages','회로·핀 근거'),('bom','BOM 미완료'),('decisions','논의 순서'),('sources','출처')]
css='''*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#f2f5f8;color:#192b3b;font:16px/1.75 "Segoe UI","Malgun Gothic",sans-serif}nav{position:fixed;width:225px;height:100vh;overflow:auto;background:#142b3e;color:#fff;padding:30px 22px}nav b{font-size:20px;display:block;margin-bottom:24px}nav a{display:block;padding:9px 4px;color:#d7e4ee;text-decoration:none}nav a:hover{color:#fff;background:#27465f}main{margin-left:225px;max-width:1430px;padding:36px 48px 90px}section{scroll-margin-top:20px;margin-bottom:34px;background:white;border:1px solid #dce4eb;border-radius:14px;padding:32px}h1{font-size:38px;line-height:1.35;margin:12px 0}h2{font-size:25px;margin:0 0 18px}h3{font-size:20px;line-height:1.5;margin:14px 0}.eyebrow{font-size:12px;letter-spacing:2px;color:#346b85}.lead{font-size:19px;color:#506579}.verdict{background:#fff3e7;border-left:5px solid #bd5f18;padding:20px;margin:22px 0}.verdict b{font-size:23px}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.cards div{background:#edf5f9;padding:16px;border-radius:8px;font-size:13px}.cards strong{display:block;font-size:30px;color:#145678}.finding{border:1px solid #d7e2eb;border-radius:12px;margin:20px 0;padding:24px;scroll-margin-top:20px}.finding header{display:flex;gap:15px;align-items:center}.badge{font-size:12px;font-weight:700;padding:4px 10px;border-radius:20px}.red{background:#ffe7e7;color:#92262f}.green{background:#e1f4eb;color:#146044}.amber{background:#fff0cc;color:#795813}dt{font-size:13px;font-weight:700;color:#4c657a;margin-top:15px}dd{margin:4px 0 0}footer{border-top:1px solid #e4ebf0;padding-top:12px;margin-top:20px;font-size:12px;color:#65798a}a{color:#13658f;overflow-wrap:anywhere}small{display:block;color:#667d8e;font-size:12px}table{border-collapse:collapse;width:100%;font-size:13px}th,td{text-align:left;padding:11px;border-bottom:1px solid #dfe7ed;vertical-align:top;min-width:80px;overflow-wrap:anywhere}th{background:#e9f1f6}tr:nth-child(even){background:#f8fafc}.scroll{overflow:auto;max-width:100%;margin:15px 0}details{border:1px solid #dce4eb;border-radius:8px;padding:14px;margin:12px 0}summary{cursor:pointer;font-weight:600}img{width:100%;background:white}input{width:100%;padding:13px;border:1px solid #b0c4d3;border-radius:7px;font:inherit}code{font-size:12px;overflow-wrap:anywhere}button{cursor:pointer;padding:8px 12px;background:#e4eef4;border:0;border-radius:6px}li{margin-bottom:15px}[hidden]{display:none!important}@media(max-width:850px){nav{position:static;width:100%;height:auto;padding:16px}nav b{margin-bottom:8px}nav a{display:inline-block;margin-right:10px}main{margin:0;padding:15px}section{padding:20px}h1{font-size:29px}.cards{grid-template-columns:repeat(2,1fr)}.finding{padding:16px}}@media print{nav,input,button{display:none}main{margin:0;padding:0;max-width:none}section{border:0;padding:10px;break-before:page}.finding{break-inside:avoid}.scroll{overflow:visible}body{background:white;font-size:11pt}a{color:#222}}'''
js='''const s=document.querySelector('#search');s.addEventListener('input',()=>{let n=0;document.querySelectorAll('.finding').forEach(e=>{e.hidden=!e.dataset.search.includes(s.value.trim().toLowerCase());if(!e.hidden)n++});document.querySelector('#no-results').hidden=n!==0});document.querySelector('#print').onclick=()=>{s.value='';s.dispatchEvent(new Event('input'));window.print()};'''
(HERE/'REVIEW.html').write_text('<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Capture008 데이터시트 검토 보고서</title><style>'+css+'</style><nav><b>R2 · REVIEW 008</b>'+''.join('<a href="#'+i+'">'+t+'</a>' for i,t in nav)+'<button id="print">인쇄 / PDF 저장</button></nav><main>'+''.join(content)+'</main><script>'+js+'</script></html>',encoding='utf-8')
after={p.relative_to(ROOT).as_posix():sha(p) for p in tracked}
assert before==after
validation=dict(status='REPORT_ONLY_STATIC_REVIEW_NOT_MANUFACTURING_APPROVAL',edif_sha256=sha(edif),flattened_pins=len(pins),parts=len(parts),pages=pages,channels=len(channels),properties_compared=['Value','Population','MPN','Footprint'],edif_property_scope='ASCII fields only; all fields compared with native XML',native_connectivity_match=True,firmware_calibration_match=True,address_straps_match=True,source_and_package_files_unchanged=len(tracked),bom_open_items=len(incomplete),findings=len(findings),fresh_erc=False,capture_drc=False,pcb_review=False,limitations=['No bench test','No executable firmware review','MOSCATO internals excluded','No circuit or configuration changes'])
(HERE/'VALIDATION.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2),encoding='utf-8')
(HERE/'INPUT_SHA256.json').write_text(json.dumps(before,ensure_ascii=False,indent=2),encoding='utf-8')
(HERE/'README_KO.txt').write_text('Capture008 데이터시트 기준 1차 설계 검토\n\nREVIEW.html을 브라우저에서 열어 읽으세요. 인터넷 없이 본문과 CSV를 확인할 수 있습니다.\nsources/는 제조사 PDF 사본입니다. 회로 미리보기 링크는 같은 저장소의 R2_CAPTURE_FINAL_008을 참조합니다.\n판정은 제작 승인 보류이며 회로/BOM/firmware 수정은 없습니다. 검토 제안은 사용자와 논의 후 적용합니다.\n검토 대상 EDIF SHA256 및 실제 비교 결과는 VALIDATION.json, 입력 hash는 INPUT_SHA256.json입니다.\n기존 ERC와 이번 EDIF 재비교는 별개이며 실제 Capture DRC/PCB/bench 검증은 미실시입니다.\n',encoding='utf-8')
print(json.dumps(validation,ensure_ascii=False,indent=2))
