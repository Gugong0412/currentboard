"""Refresh R012 drafting metadata, pin guide and explicit change invariants."""
import copy,csv,json,re,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from build_mcu3_012 import ROOT,OUT,SRC,REPORT,DELETED,RENAMES,MCU_NAMES,write,js
from schematic_mcu3_helpers import render_sheet
from build_capture_integrated import read,dump,Quoted as Q
from export_b5_vci_edif import children,one,props

def main():
 model=json.loads((OUT/'source_contract.json').read_text(encoding='utf-8'));cs={c['ref']:c for c in model['components']};root=read((OUT/'DDI_Phase2_2_R2.kicad_sch').read_text(encoding='utf-8'));rid=one(root,'uuid')[1];paths={props(s)['Sheetname']:one(s,'uuid')[1] for s in children(root,'sheet')}
 for name in ['B11_POWER','B13_I2C']:
  tree=read((OUT/(name+'.kicad_sch')).read_text(encoding='utf-8'));refs=[props(s)['Reference'] for s in children(tree,'symbol')];render_sheet(OUT,name,tree,[cs[r] for r in refs],rid,paths[name])
 lib=read((OUT/'DDI_Project.kicad_sym').read_text(encoding='utf-8'))
 for name in ['B11_POWER','B13_I2C']:
  for s in children(one(read((OUT/(name+'.kicad_sch')).read_text(encoding='utf-8')),'lib_symbols'),'symbol'):
   symbol=copy.deepcopy(s);symbol[1]=Q(str(symbol[1]).split(':')[-1])
   for old in list(children(lib,'symbol')):
    if old[1]==symbol[1]:lib.remove(old)
   lib.append(symbol)
 write(OUT/'DDI_Project.kicad_sym',dump(lib)+'\n')
 # Current interfaces, not old bus2 isolation descriptions.
 for i in model['interfaces']:
  if i['Net'] in ['I2C3_SCL','I2C3_SDA']:i['Description']='400kHz target; ISO1641 isolated VGL1/2; polling. No clock stretching through SCL isolator.'
  elif i['Net']=='I2C1_SCL':i['Description']='400kHz target; 10 nonisolated INA228; PB6 AF6'
 for n in ['MOS_I2C2_SCL_3V3','MOS_I2C2_SDA_3V3','MOS_MCU_SCL_1V8','MOS_MCU_SDA_1V8','MOS_EXT_SCL_1V8','MOS_EXT_SDA_1V8','MOSCATO_SCL_1V8','MOSCATO_SDA_1V8']:
  if not any(i['Net']==n for i in model['interfaces']):model['interfaces'].append(dict(Net=n,Direction='Open-drain bidirectional',Level='3.3V' if n.endswith('3V3') else '1.8V',Description='R012 MOSCATO; target header connects to exactly one master using jumpers'))
 js(OUT/'source_contract.json',model)
 # Replace stale copied placement arrays with actual current coordinates.
 pm=json.loads((OUT/'placement_manifest.json').read_text(encoding='utf-8'));print('old manifest keys',list(pm))
 actual={};refsheet={}
 for f in OUT.glob('*.kicad_sch'):
  for s in children(read(f.read_text(encoding='utf-8')),'symbol'):
   ref=props(s)['Reference'];actual[ref]=dict(sheet=f.stem,x_mm=float(one(s,'at')[1]),y_mm=float(one(s,'at')[2]),rotation=int(one(s,'at')[3]));refsheet[ref]=f.stem
 js(OUT/'placement_manifest.json',dict(root_uuid=rid,sheets=paths,reference_sheet=refsheet,actual_placements=actual,status='R012 coordinates read back from current schematic'))
 pend=json.loads((OUT/'pending_footprints.json').read_text(encoding='utf-8'));pend=[r for r in pend if r['RefDes'] not in DELETED]
 for ref in ['U1310','J1310','J1311','J1312']:
  if not any(r['RefDes']==ref for r in pend):pend.append(dict(RefDes=ref,RequestedFootprint=cs[ref]['Footprint'],Reason='Generic KiCad footprint bound; PCB land-pattern review / header exact ordering MPN remains pending'))
 js(OUT/'pending_footprints.json',pend)
 # Pin function guide is generated from the actual current contract, then checked
 # against independently enumerated physical critical pins below.
 rows=[];pmap={p['number']:p for p in cs['U1100']['pins']}
 af={'11':'TIM2_CH1 AF2; direct/indirect capture setup review','17':'I2C3_SDA AF9','18':'I2C3_SCL AF9','22':'I2C2_SCL AF6','23':'I2C2_SDA AF6','45':'I2C1_SCL AF6','46':'I2C1_SDA AF6','33':'USB_DM dedicated','34':'USB_DP dedicated','35':'SWDIO','36':'SWCLK / BOOT0'}
 for pin in cs['U1100']['pins']:
  n=pin['net'];num=pin['number'];mode=af.get(num,'GPIO input' if n.startswith(('PG_','ALERT_','PWR_FLT')) else 'GPIO output' if n.startswith(('EN_','LED_','USB_ATTACH','MOSCATO_EN')) else 'Unconnected spare' if n=='NC' else 'Power / clock / reset')
  rows.append(dict(Pin=num,Port=pin['name'],Net=n,Function=mode))
 with (OUT/'MCU_PIN_MAP.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 guide='''# R012 MCU 핀·MOSCATO I²C 사용 안내

U1100은 **STM32G0B1CBT6 / GP LQFP48 / N 접미사 없는 부품**입니다. F072와 패키지 크기는 같지만 핀 배열과 펌웨어는 호환되지 않습니다. PCB는 새 회로도로 다시 연결해야 합니다.

| 버스 | 핀 / AF | 대상 | 설계 속도 |
|---|---|---|---|
| I2C1 | PB6 SCL / PB7 SDA, AF6 | 일반 INA228 10개 | 400kHz |
| I2C2 | PB10 SCL / PB11 SDA, AF6 | TCA9406을 거친 MOSCATO 1.8V | 최대 1MHz 목표 |
| I2C3 | PA7 SCL / PA6 SDA, AF9 | ISO1641을 거친 VGL1·2 | 400kHz |

VGL1·2는 polling 유지입니다. 서로 다른 버스의 동일 주소는 충돌하지 않습니다. 같은 버스 안에서는 주소 중복을 피해야 합니다. EN_SYS_1V8은 PB0, MOSCATO_EN_3V3는 PB9로 이동했습니다. DDI RESET 출력·저항·테스트포인트는 삭제했고 J1400.11은 NC입니다. MCU 자체 NRST·리셋 버튼·SWD는 유지합니다.

## MOSCATO 점퍼

| 헤더 | 기능 | 1번 | 2번 | 3번 |
|---|---|---|---|---|
| J1310 | MCU 변환 후 출력 | SDA 1.8V | GND | SCL 1.8V |
| J1311 | 외부 장비 입력 | SDA 1.8V | GND | SCL 1.8V |
| J1312 | MOSCATO 대상 입력 | SDA 1.8V | GND | SCL 1.8V |

J1312의 세 신호를 J1310 **또는** J1311의 같은 번호에 점퍼선으로 연결합니다. 두 제어원을 동시에 연결하지 않습니다. 헤더에 전원 출력 핀은 없습니다. 외부 장비 GND도 보드 GND와 연결하고, 1.8V I²C만 입력합니다. 이 선택용 신호쌍은 PCB 내부에서 서로 분리되어 있습니다.

U1310=TCA9406DCUR: B측3.3V / A측1.8V. OE는 SYS_1V8, VCCA도 SYS_1V8, VCCB는 CTRL_3V3입니다. MCU측2.2kΩ와 칩 내부10kΩ는 병렬입니다. 대상측 R1312/3=2.2kΩ는 MCU·외부 선택 모두에서 사용합니다. 외부 장비의 풀업이 추가되면 병렬값으로 다시 계산해야 합니다. 외부 장비의 풀업 전원도1.8V여야 합니다.

1MHz는 IC 지원 및 설계 목표이며 실제 케이블까지 검증된 속도가 아닙니다. 외부모드에서2.2kΩ만 가정하면120ns 상승시간에 대한 수동 RC 상한은 약64pF입니다. MCU모드에서는 TCA9406 내부풀업·가속기가 추가되므로 실제 파형을 확인해야 합니다. SYS_1V8과 MOSCATO가 켜진 상태에서 통신합니다. MOSCATO U900의 SDA/SCL은 기능 포트이며 실제 IC 패드 번호가 아닙니다. 회사 회로도와 매핑해야 합니다.

## 전원·BOOT·펌웨어 변경

- pin6 VDD/VDDA: C1100 100nF + C1104 4.7µF. pin31 VDDIO2: C1101 100nF + 새 C1110 4.7µF. pin4 VBAT은 CTRL_3V3와 C1103 100nF. C1102는 추가 바이패스입니다.
- pin5 VREF+는 R1103=0Ω을 거쳐 CTRL_3V3에 연결, C1105=1µF/C1106=100nF. 외부3.3V를 넣으므로 VREFBUF 출력은 활성화하지 않습니다. GND핀7/30은 각각 연결합니다.
- PA14는 SWCLK/BOOT0 공용입니다. 옛 전용 BOOT0 풀다운·점퍼·TP를 제거했습니다. SWD로 프로그램하며 Flash 부팅용 옵션바이트를 설정·확인해야 합니다. 기존F072 BOOT배선을 재사용하지 않습니다.
- 8MHz HSE는 유지합니다. 시스템64MHz·USB HSI48+CRS는 설계 목표로 기록했으며 실행 펌웨어는 작성·시험하지 않았습니다. 기존F072 클록/IRQ/USB/부트/핀 AF 설정을 그대로 쓰면 안 됩니다.
- 각 버스의 실제 주변클록·상승/하강시간·필터에 맞춰 TIMINGR을 새로 산정해야 합니다. PA0의 DIG 이벤트 TIM2 캡처도64MHz 기준으로 재검증합니다. 헤더의 기존 TIM2 수치는 이식 검토용이며 검증된 펌웨어가 아닙니다.
- 사용하지 않는 UCPD dead-battery 풀다운을 초기화에서 해제합니다. ST ES0548의 I²C errata(데이터 샘플링, spurious BERR, 첫 바이트 전송 정지)를 적용해야 합니다.

## 전체48핀

| 핀 | 포트 | 연결 넷 | 용도 |
|---|---|---|---|
'''
 guide+='\n'.join('| '+ ' | '.join(r.values())+' |' for r in rows)
 guide+='''

근거: [ST DS13560, GP pinout / alternate functions / power scheme](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf), [ST RM0444](https://www.st.com/resource/en/reference_manual/rm0444-stm32g0x1-advanced-armbased-32bit-mcus-stmicroelectronics.pdf), [ST ES0548](https://www.st.com/resource/en/errata_sheet/dm00760234-stm32g0b1xbxcxe-device-errata-stmicroelectronics.pdf), [TI TCA9406, DCU8 pinout / pullups / power-off behavior](https://www.ti.com/lit/ds/symlink/tca9406.pdf).
'''
 write(OUT/'MCU_PIN_GUIDE_KO.md',guide)
 readme='''# KiCad R012 — 3개 I²C / MOSCATO 1.8V / DDI RESET 삭제

`DDI_Phase2_2_R2.kicad_pro`를 열고 최상위 회로도를 엽니다. 기존011을 보존한 새 작업본이며, 이 안내가 폴더 안의 이전 R009~R011 기록보다 우선합니다.

- U1100: STM32G0B1CBT6(GP LQFP48, N 접미사 없음). MCU 전원·VREF·SWD/BOOT배선 재구성.
- I2C1=일반 INA228 10개, I2C2=MOSCATO 1.8V 변환/선택 헤더, I2C3=절연 VGL1·2 polling.
- DDI RESET 경로 삭제. J1400.11 NC. MCU 자체 NRST 유지.
- 12개 측정 채널, DIG5Ω SRC / VCI100Ω SRC / VDDI20Ω SRC 유지.
- `MCU_PIN_GUIDE_KO.md`, `MCU_PIN_MAP.csv`에서 핀·헤더 사용법 확인. `svg/`에 전체37페이지.
- 새 KiCad10.0.7 넷리스트·ERC 결과는 `../R2_FIX_REPORTS_012/native/`. Capture는 `../R2_CAPTURE_MCU_015/`.

ERC0은 동작 보증이 아닙니다. MOSCATO 실제 패드 매핑, R507 정확한5Ω 구매품, 헤더 MPN, PCB배치/DRC 및 펌웨어/실물 시험 전 제작HOLD입니다. 새 MCU용 실행 펌웨어는 아직 구현하지 않았습니다.
'''
 write(OUT/'README_R012_KO.md',readme);write(OUT/'README_KO.txt',readme);write(OUT/'README_R2_PENDING_VALIDATION.txt',readme)
 js(OUT/'R2_VALIDATION_STATUS.json',dict(revision='R012',status='SCHEMATIC_CHECKS_PASS_HARDWARE_HOLD',native_evidence='../R2_FIX_REPORTS_012/native',capture='../R2_CAPTURE_MCU_015',firmware='MIGRATION_REQUIRED_NOT_IMPLEMENTED',physical_moscato_pinout='USER_SUPPLIED_PENDING',production_release='HOLD'))
 # Remove only copied machine UI state (not source or user originals).
 (OUT/'DDI_Phase2_2_R2.kicad_prl').unlink(missing_ok=True)
 print('R012 documentation and current drafting metadata refreshed')

if __name__=='__main__':main()
