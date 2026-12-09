"""Package R012/Capture015 documentation and comparison viewer, preserving originals."""
import json,re,zipfile,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];CAP=ROOT/'R2_CAPTURE_MCU_015';REP=ROOT/'R2_FIX_REPORTS_012';SRC=ROOT/'R2_REPAIRED_012'
def write(p,s):p.write_text(s,encoding='utf-8',newline='\n')
def main():
 readme='''# Capture015 — MCU 3개 I²C / MOSCATO 선택 / DDI RESET 삭제

**R2_ALL_MCU_015.edf** 하나를 새 Capture/Allegro Design Entry CIS17.2 프로젝트로 import합니다. 기존014 캐시와 섞지 마세요. 기능별13페이지 + ROOT1장, 총14페이지입니다.

- P10 MCU: STM32G0B1CBT6와 전원/VREF/SWD/BOOT 변경. 기존 BOOT0 점퍼 제거. MCU 자체 리셋 유지.
- P13 추가: TCA9406 3.3→1.8V, MCU/외부/대상 헤더3개. 각 헤더1=SDA,2=GND,3=SCL. J1312를 J1310 또는 J1311 한쪽에만 연결.
- P06/P12: DDI RESET 삭제, U1300 미사용입력 GND/출력 NC, J1400.11 NC.
- P07: MOSCATO 기능 포트 SDA/SCL 추가. 실제 IC 패드번호는 회사 회로도와 매핑해야 함.
- P09: VGL 버스명 I2C3로 변경, polling 유지. 다른 측정채널/전원과 기존 레이아웃은 유지.

부품·핀·배선·라벨 연결좌표100mil(0.100inch). 저항 지그재그, Value 기본표시, 개별핀, 실제 전원심볼 GND/GND_F/USB_GND를 유지합니다. PWR_RTN은 배선과넷이름만 사용하며 GND와 합치지 않습니다.

## Import / 검토

1. 최소 pin-to-pin spacing을0.100inch로 import하고 별도 축소를 적용하지 않습니다.
2. 페이지가 잘리면 Page Size를 생성된 도면크기 이상 Custom으로 설정합니다. Grid Reference Width는 편집격자가 아닙니다.
3. 편집 Schematic Page Editor grid는1/1, Pointer snap to grid를 켭니다.
4. P10 MCU 전원핀/핀17·18·22·23·45·46, P13 모든헤더, P12 J1400.11과 P06 U1300.3/6를 확인합니다.
5. 회사 PC에서 DSN DRC와 내보낸 넷리스트를 확인합니다. **실제 Capture17.2 import는 여기서 실행하지 않았습니다.** NC X는 그래픽이며 Capture의 Is No Connect 속성은 별도 확인해야 합니다.

`COMPARE.html`에서014/015를 같은 탭으로 비교합니다. P13은 새 페이지입니다. `reference/after/`는 EDIF를 렌더링한 SVG이며 실제 Capture 화면은 아닙니다. `source_symbols/`는 생성 중 사용한 개별 KiCad페이지 심볼 자료입니다. 가져올 전체파일은 최상위 R2_ALL_MCU_015.edf입니다.

## 검증

새 KiCad012 넷리스트의385개 부품/1,058핀/12개 INA228을 통합EDIF와 대조했습니다. 각 페이지의 도형 배선 접속, 계층연결,100mil 좌표,Value/MPN/실장속성을 검사했습니다. 원본011/014는 보존합니다.

펌웨어 이식·실제 케이블1MHz·PCB/실물 시험은 미완료입니다. R5075Ω 구매품·MOSCATO 실제패드·헤더MPN 등 미확정항목은 그대로 제작HOLD입니다. 세부 핀표/전원/BOOT설명은 [MCU 핀 안내](../R2_REPAIRED_012/MCU_PIN_GUIDE_KO.md)를 참고하세요.
'''
 for n in ['README_KO.md','README_KO.txt']:write(CAP/n,readme)
 old=(ROOT/'R2_CAPTURE_SRC_014/COMPARE.html').read_text(encoding='utf-8');viewer=old.replace('014','015').replace('013','014').replace('R2_ALL_SRC_015.edf','R2_ALL_MCU_015.edf')
 viewer=viewer.replace('NC 19핀 선 복원 · X 크기 통일','NC 25핀 · 핀 선 및 X').replace('12채널/379개 부품 연결 유지','12채널/385개 부품 · G0B1 3개 I²C').replace('DIG는 5Ω·SRC 피드백, VCI는 SRC, VDDI는 SRC 유지. 014 배치 보존. R507 구매품 미확정.','MCU 변경·DDI RESET 삭제·MOSCATO 1.8V 선택헤더 추가. DIG/VCI/VDDI SRC 유지. 실제부품/펌웨어/PCB 검증 전 HOLD.')
 pages=json.loads((CAP/'checks/VIEWER_PAGES.json').read_text());pages=[p for p in pages if p['name']!='ROOT']+[dict(name='ROOT')]
 for p in pages:p['title']=p['name'].replace('_',' ')
 viewer=re.sub(r'const pages=\[.*?\];const tabs=',lambda _: 'const pages='+json.dumps(pages)+';const tabs=',viewer)
 write(CAP/'COMPARE.html',viewer)
 write(CAP/'reference/before/P13_MOSCATO_I2C.svg','<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="700"><rect width="1200" height="700" fill="white"/><text x="60" y="150" font-size="32" font-family="sans-serif">New page in 015: no equivalent page in 014</text></svg>')
 report='''# R012 회로 변경 / Capture015 검증 기록

사용자가 승인한 MCU3개 I²C·MOSCATO MCU/외부 선택·DDI RESET 삭제를 반영했습니다. 원본R011은SHA256으로108파일 보존을 확인했습니다. 기존Capture014도수정하지 않았습니다.

| 항목 | 결과 |
|---|---|
| MCU | U1100 STM32G0B1CBT6, GP LQFP48 / non-N |
| I2C1 | PB6/PB7 AF6, 기존 INA22810채널 |
| I2C2 | PB10/PB11 AF6, MOSCATO 1.8V / TCA9406DCUR |
| I2C3 | PA7/PA6 AF9, 절연 VGL1·2 polling |
| 이동GPIO | EN_SYS_1V8→PB0, MOSCATO_EN_3V3→PB9 |
| 삭제 | R1301/R1303/R1305/TP1506 DDI RESET, R1101/J1101/TP1501 구BOOT0 |
| 미사용 | U1300.3=GND, U1300.6=NC, J1400.11=NC, MCU PD0~3=NC |
| 추가 | U1310, C1110, C1310/1, R1310~3, J1310~2, TP1310/1 |
| 유지 | DIG5Ω SRC, VCI100Ω SRC, VDDI20Ω SRC,12채널 |

## 실제 회로도 대조

KiCad10.0.7로 **최종 실제 회로도에서 새 XML넷리스트와 ERC**를 생성했습니다. 계약/BOM/펌웨어 정의 대조8,599항목 통과, ERC37페이지 **0위반**, 물리부품385개, 물리핀1,058개, NC25핀입니다. `native/verification_summary.json`이 최종 결과이며 `native_initial/`은 초안 검증 이력입니다.

`CHANGE_INVARIANTS.json`은 별도검사로 MCU 주요22개 물리핀/TCA9406 8개 물리핀, 헤더신호쌍 분리, DDI RESET삭제, 측정관련160개부품의연결/값/실장보존, 펌웨어12채널환산정의보존(단VGL버스2→3)을 확인합니다. `CHANGE_SCOPE.json`에 추가·삭제목록이 있습니다.

Capture015는 새XML기준385부품/1,058핀/14페이지를 대조했습니다.100mil 격자, 계층접속, 도형배선, Value 기본표시 및부품속성을 검사했습니다. 새P10은MCU/전원/클록/SWD/서비스를한장에, 새P13은MOSCATO변환/선택헤더를한장에배치했습니다. 다른페이지는기존배치를보존하며변경연결만반영했습니다. `../R2_CAPTURE_MCU_015/checks/VALIDATION.json` 참조.

## 데이터시트 적용 및 남은 사항

ST DS13560의 GP LQFP48핀배열, AF, VDD/VDDA·VREF·VDDIO2전원구성을 반영했습니다. pin6에100nF+4.7µF, pin31에100nF+추가4.7µF, pin5에1µF+100nF, VBAT은3.3V에연결합니다. 새로운MCU는F072핀호환교체품이아니며PCB와펌웨어를함께이식해야합니다. PA14/SWCLK/BOOT0공용으로구BOOT점퍼를없앴고Flash부팅옵션바이트설정이필요합니다.

TCA9406의DCU8물리핀배열과VCCA1.8V/VCCB3.3V/OE=VCCA를반영했습니다.1MHz는IC의지원조건및설계목표이고실제점퍼/케이블의인증결과가아닙니다. 외부1.8V장비와MCU헤더를동시에연결하지않아야합니다. MOSCATO U900의SDA/SCL은논리포트로실제패드번호는회사자료로확정해야합니다.

실행펌웨어는미구현입니다. 각버스TIMINGR,64MHz클록,USB HSI48/CRS,IRQ/AF/TIM2캡처,Flash부팅,UCPD풀다운해제,ST ES0548 I²C우회조치를검증해야합니다. 기존TIM2설정값은이식검토자료일뿐동작확인값이아닙니다.

ERC0·정적검사는하드웨어동작/측정정확도를보증하지않습니다. 실제Capture17.2 import/DSN DRC, PCB Kelvin배선/DRC,실물기동/통신/측정은미실행입니다. R5075Ω최종MPN,추가헤더MPN,일부풋프린트검토등기존미결도유지합니다. **제작승인HOLD 유지**.

근거 및 전체48핀·헤더표: [MCU_PIN_GUIDE_KO.md](../R2_REPAIRED_012/MCU_PIN_GUIDE_KO.md).
'''
 write(REP/'README_KO.md',report)
 readme=(ROOT/'README.md').read_text(encoding='utf-8');readme=readme.replace('현재 회로 기준은 `R2_REPAIRED_011`이며 VGL1·2는 절연 I2C2 polling을 유지합니다.','현재 회로 기준은 `R2_REPAIRED_012`이며 VGL1·2는 절연 I2C3 polling을 유지합니다.')
 section='''## 최신본 — KiCad012 / Capture015

**STM32G0B1CBT6로 교체해 I²C3개를 분리**했습니다. I2C1=일반INA22810개, I2C2=MOSCATO1.8V변환·MCU/외부선택헤더, I2C3=절연VGL1·2 polling. **DDI RESET 삭제**, MCU자체NRST는유지합니다. DIG5Ω/VCI/VDDI SRC피드백과12채널유지, 원본011/014보존.

[KiCad012 ZIP](R2_KiCad_MCU3_012.zip) · [Capture015 ZIP](R2_Capture17_MCU3_015.zip) · [전체 EDIF](R2_CAPTURE_MCU_015/R2_ALL_MCU_015.edf) · [사용법](R2_CAPTURE_MCU_015/README_KO.md) · [014/015 비교](R2_CAPTURE_MCU_015/COMPARE.html) · [MCU 핀·점퍼 안내](R2_REPAIRED_012/MCU_PIN_GUIDE_KO.md) · [SVG37페이지](R2_REPAIRED_012/svg) · [변경·검증보고서](R2_FIX_REPORTS_012/README_KO.md)

KiCad 새넷리스트8,599항목 통과/ERC0. Capture385부품·1,058핀·14페이지·100mil대조통과. 실제Capture17.2/PCB/실물은미검증이며 **새MCU 실행펌웨어는이식필요, 제작HOLD 유지**.

## 이전본 — KiCad011 / Capture014'''
 if '## 최신본 — KiCad011 / Capture014' in readme:readme=readme.replace('## 최신본 — KiCad011 / Capture014',section)
 write(ROOT/'README.md',readme)
 attrs=(ROOT/'.gitattributes').read_text(encoding='utf-8')
 if 'R2_REPAIRED_012/**' not in attrs:write(ROOT/'.gitattributes',attrs+'\n# R012/015 exact evidence bytes.\nR2_REPAIRED_012/** -text whitespace=cr-at-eol\nR2_FIX_REPORTS_012/** -text whitespace=cr-at-eol\nR2_CAPTURE_MCU_015/** -text whitespace=cr-at-eol\nR2_REPAIRED_012/svg/*.svg whitespace=-blank-at-eol,cr-at-eol\n')
 for folder,target in [(SRC,'R2_KiCad_MCU3_012.zip'),(CAP,'R2_Capture17_MCU3_015.zip')]:
  with zipfile.ZipFile(ROOT/target,'w',zipfile.ZIP_DEFLATED) as z:
   for p in sorted(folder.rglob('*')):
    if p.is_file():z.write(p,folder.name+'/'+p.relative_to(folder).as_posix())
 print('R012 / Capture015 docs and ZIP packages updated')
if __name__=='__main__':main()
