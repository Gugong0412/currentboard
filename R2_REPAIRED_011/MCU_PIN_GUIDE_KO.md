# MCU 핀 연결·용도 — KiCad R2-011

U1100: STM32F072CBT6 / LQFP48. KiCad R2-011의 새 native 넷리스트에서 48핀 전부 추출했습니다. 010과 MCU 배선은 동일합니다.
원본: [검증 넷리스트](../R2_FIX_REPORTS_011/native/verified_netlist.xml). [엑셀용 CSV](MCU_PIN_MAP.csv).

표의 방향은 MCU 기준 설계 용도입니다. 실제 GPIO 모드·AF 번호·속도·풀업·초기값·인터럽트 설정이 실행 펌웨어에 구현됐다는 의미는 아닙니다.
각 핀 이름의 마지막 숫자는 KiCad 심볼의 물리 핀 번호 접미사이므로 표에서는 제거했습니다.

## 전체 48핀

|물리 핀|MCU 핀|연결 넷|용도 구분|설명|
|---|---|---|---|---|
|1|VBAT|CTRL_3V3|전원|백업 도메인 전원. 별도 배터리 대신 CTRL_3V3 연결|
|2|PC13|PG_CTRL_3V3|입력|CTRL 3.3V 전원 정상 여부|
|3|PC14|PG_AUX_5V|입력|AUX 5V 전원 정상 여부|
|4|PC15|PWR_FLT_N|입력|입력 전원 고장 알림, Low 활성|
|5|PF0_OSC_IN|HSE_IN|클록 입력|외부 크리스털 입력|
|6|PF1_OSC_OUT|HSE_OUT|클록 출력|외부 크리스털 출력|
|7|NRST|MCU_NRST|리셋|MCU 리셋, Low 활성|
|8|VSSA|GND|접지|아날로그 접지|
|9|VDDA|MCU_VDDA|전원|아날로그 전원|
|10|PA0|ALERT_VDDI_DIG_N|입력|DIG INA228 ALERT, Low 활성|
|11|PA1|EN_VBAT|출력|VBAT 전원 활성화|
|12|PA2|EN_VDDI_DIG|출력|DIG 전원 활성화|
|13|PA3|EN_VDDI|출력|VDDI 공통 전원 활성화|
|14|PA4|EN_VCI|출력|VCI 전원 활성화|
|15|PA5|EN_VDDIO1V2|출력|VDDIO 1.2V 전원 활성화|
|16|PA6|EN_SYS_1V8|출력|SYS 1.8V 전원 활성화|
|17|PA7|MOSCATO_EN_3V3|출력|MOSCATO 활성화 제어. MOSCATO 내부 회로는 별도 설계 범위|
|18|PB0|DDI_RESET_N_3V3|출력|DDI 리셋 제어, Low 활성|
|19|PB1|USB_ATTACH_3V3|출력|USB 연결 제어|
|20|PB2|PG_VBAT|입력|VBAT 전원 정상 여부|
|21|PB10|I2C2_SCL|I²C|I2C2 클록, 절연측 VGL 측정 통신|
|22|PB11|I2C2_SDA|I²C|I2C2 데이터, 절연측 VGL 측정 통신|
|23|VSS|GND|접지|디지털 접지|
|24|VDD|CTRL_3V3|전원|디지털 전원|
|25|PB12|PG_VDDI_DIG|입력|DIG 전원 정상 여부|
|26|PB13|PG_VDDI|입력|VDDI 전원 정상 여부|
|27|PB14|PG_VCI|입력|VCI 전원 정상 여부|
|28|PB15|PG_VDDIO1V2|입력|VDDIO 1.2V 전원 정상 여부|
|29|PA8|PG_SYS_1V8|입력|SYS 1.8V 전원 정상 여부|
|30|PA9|ALERT_VDDI_N|입력|VDDI INA228 ALERT, Low 활성|
|31|PA10|ALERT_VCI_N|입력|VCI INA228 ALERT, Low 활성|
|32|PA11|USB_DM_MCU|USB|USB D−|
|33|PA12|USB_DP_MCU|USB|USB D+|
|34|PA13|SWDIO_MCU|디버그|SWD 데이터, 펌웨어 다운로드/디버깅|
|35|VSS|GND|접지|디지털 접지|
|36|VDDIO2|CTRL_3V3|전원|별도 I/O 전원 VDDIO2|
|37|PA14|SWCLK_MCU|디버그|SWD 클록, 펌웨어 다운로드/디버깅|
|38|PA15|ALERT_AVDDH1_N|입력|AVDDH1 INA228 ALERT, Low 활성|
|39|PB3|ALERT_AVDDH2_S_O_N|입력|AVDDH2 S/O INA228 ALERT, Low 활성|
|40|PB4|ALERT_VGH1_N|입력|VGH1 INA228 ALERT, Low 활성|
|41|PB5|LED_STATUS|출력|상태 LED 제어|
|42|PB6|I2C1_SCL|I²C|I2C1 클록, 비절연측 측정 통신|
|43|PB7|I2C1_SDA|I²C|I2C1 데이터, 비절연측 측정 통신|
|44|BOOT0|MCU_BOOT0|입력|부팅 모드 선택|
|45|PB8|LED_FAULT|출력|오류 LED 제어|
|46|PB9|MCU_SPARE_PB9|예비|예비 GPIO. 최종 기능 미배정|
|47|VSS|GND|접지|디지털 접지|
|48|VDD|CTRL_3V3|전원|디지털 전원|

## PG, ALERT, polling, charge 구분

- PG: 전원 IC가 출력 전압의 정상 여부를 알리는 상태 신호입니다. PG 입력 8개는 PC13, PC14, PB2, PB12~PB15, PA8입니다.
- ALERT: INA228의 설정된 조건을 알리는 별도 신호입니다. MCU 연결 6개는 PA0, PA9, PA10, PA15, PB3, PB4입니다. 어떤 조건을 사용할지는 INA228 레지스터와 펌웨어 설정에 달려 있습니다.
- Polling: MCU가 주기적으로 I²C를 읽는 방식입니다. ALERT가 있는 채널도 polling할 수 있습니다. VGL만 사용하는 특별한 전류 측정 알고리즘이 아닙니다.
- Charge: 누적 전하량 차이로 평균 전류를 구하는 방법입니다. Iavg = ΔQ / Δt. 읽는 방식(polling/이벤트 알림)과 계산 방식(charge)은 별개입니다.
- 의도한 평균 구간은 전원 안정화 이후부터 종료 전까지이며, 켜짐/꺼짐 과정은 제외하고 전원이 유지되는 슬립/동작 전환은 포함합니다. 슬립 전류를 임의로 0으로 강제하지 않습니다.
- 전체 채널 charge 기반 계산과 읽기 주기는 실행 펌웨어에서 구현·검증해야 합니다. 현재 정의 파일만으로 구현 완료를 판단하지 않습니다.

|채널|I²C 버스|MCU에 별도 ALERT 연결|
|---|---|---|
|DIG, VDDI, VCI, AVDDH1, AVDDH2 S/O, VGH1|I2C1|있음|
|AVDDH2 GM, VGH2, VDDI LPDP, VDDI OSC|I2C1|없음|
|VGL1, VGL2|I2C2, 절연 경유|없음|

I²C는 풀업을 사용하는 버스이며 SDA는 양방향입니다. SCL도 클록 스트레칭 등 버스 조건을 고려해야 하므로 단순 push-pull GPIO 출력으로 취급하지 않습니다.
ALERT/PG 신호를 전원 EN과 혼동하지 않습니다. EN은 MCU 출력이며 PG/ALERT는 MCU 입력 용도입니다.

## 회로도 위치

- [MCU 코어·GPIO](svg/DDI_Phase2_2_R2-B11_CORE.svg)
- [MCU 전원](svg/DDI_Phase2_2_R2-B11_POWER.svg)
- [크리스털](svg/DDI_Phase2_2_R2-B11_CLOCK.svg)
- [SWD·리셋·부트](svg/DDI_Phase2_2_R2-B11_DEBUG.svg)
- Capture014: P10_MCU. [전체 파일·사용법](../R2_CAPTURE_SRC_014/README_KO.md)

## 이번 변경과 한계

VCI만 R545 DNP/R546 FIT로 바꿔 SRC 피드백으로 선택했습니다. DIG5Ω SRC, VDDI SRC는 유지합니다.
MCU 핀 배정과 12채널은 변경하지 않았습니다. 부품 MPN/풋프린트 미확정, 실제 MCU 통신/펌웨어/PCB 검증 등 기존 제작 보류 항목은 그대로입니다.
