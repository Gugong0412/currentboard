# R012 MCU 핀·MOSCATO I²C 사용 안내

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
| 1 | PC13 | PG_CTRL_3V3 | GPIO input |
| 2 | PC14 | PG_AUX_5V | GPIO input |
| 3 | PC15 | PWR_FLT_N | GPIO input |
| 4 | VBAT | CTRL_3V3 | Power / clock / reset |
| 5 | VREF+ | MCU_VREF | Power / clock / reset |
| 6 | VDD_VDDA | CTRL_3V3 | Power / clock / reset |
| 7 | VSS_VSSA | GND | Power / clock / reset |
| 8 | PF0_OSC_IN | HSE_IN | Power / clock / reset |
| 9 | PF1_OSC_OUT | HSE_OUT | Power / clock / reset |
| 10 | PF2_NRST | MCU_NRST | Power / clock / reset |
| 11 | PA0 | ALERT_VDDI_DIG_N | TIM2_CH1 AF2; direct/indirect capture setup review |
| 12 | PA1 | EN_VBAT | GPIO output |
| 13 | PA2 | EN_VDDI_DIG | GPIO output |
| 14 | PA3 | EN_VDDI | GPIO output |
| 15 | PA4 | EN_VCI | GPIO output |
| 16 | PA5 | EN_VDDIO1V2 | GPIO output |
| 17 | PA6 | I2C3_SDA | I2C3_SDA AF9 |
| 18 | PA7 | I2C3_SCL | I2C3_SCL AF9 |
| 19 | PB0 | EN_SYS_1V8 | GPIO output |
| 20 | PB1 | USB_ATTACH_3V3 | GPIO output |
| 21 | PB2 | PG_VBAT | GPIO input |
| 22 | PB10 | MOS_I2C2_SCL_3V3 | I2C2_SCL AF6 |
| 23 | PB11 | MOS_I2C2_SDA_3V3 | I2C2_SDA AF6 |
| 24 | PB12 | PG_VDDI_DIG | GPIO input |
| 25 | PB13 | PG_VDDI | GPIO input |
| 26 | PB14 | PG_VCI | GPIO input |
| 27 | PB15 | PG_VDDIO1V2 | GPIO input |
| 28 | PA8 | PG_SYS_1V8 | GPIO input |
| 29 | PA9 | ALERT_VDDI_N | GPIO input |
| 30 | VSS | GND | Power / clock / reset |
| 31 | VDDIO2 | CTRL_3V3 | Power / clock / reset |
| 32 | PA10 | ALERT_VCI_N | GPIO input |
| 33 | PA11 | USB_DM_MCU | USB_DM dedicated |
| 34 | PA12 | USB_DP_MCU | USB_DP dedicated |
| 35 | PA13 | SWDIO_MCU | SWDIO |
| 36 | PA14_BOOT0 | SWCLK_MCU | SWCLK / BOOT0 |
| 37 | PA15 | ALERT_AVDDH1_N | GPIO input |
| 38 | PD0 | NC | Unconnected spare |
| 39 | PD1 | NC | Unconnected spare |
| 40 | PD2 | NC | Unconnected spare |
| 41 | PD3 | NC | Unconnected spare |
| 42 | PB3 | ALERT_AVDDH2_S_O_N | GPIO input |
| 43 | PB4 | ALERT_VGH1_N | GPIO input |
| 44 | PB5 | LED_STATUS | GPIO output |
| 45 | PB6 | I2C1_SCL | I2C1_SCL AF6 |
| 46 | PB7 | I2C1_SDA | I2C1_SDA AF6 |
| 47 | PB8 | LED_FAULT | GPIO output |
| 48 | PB9 | MOSCATO_EN_3V3 | GPIO output |

근거: [ST DS13560, GP pinout / alternate functions / power scheme](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf), [ST RM0444](https://www.st.com/resource/en/reference_manual/rm0444-stm32g0x1-advanced-armbased-32bit-mcus-stmicroelectronics.pdf), [ST ES0548](https://www.st.com/resource/en/errata_sheet/dm00760234-stm32g0b1xbxcxe-device-errata-stmicroelectronics.pdf), [TI TCA9406, DCU8 pinout / pullups / power-off behavior](https://www.ti.com/lit/ds/symlink/tca9406.pdf).
