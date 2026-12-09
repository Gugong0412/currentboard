# R012 회로 변경 / Capture015 검증 기록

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
