# R2 회로 변경 내역과 검토 순서

**변경일 2026-12-15 · 대조일 2026-12-16 · KiCad R013 → R014 · Capture 016 → 017 V2**

핵심 변경은 **VGL 두 채널의 절연 측정 회로 분리**, **MOSCATO 제어 신호 변경**, **15개 전원별 내부·외부 선택 추가**다. 측정 채널은 12개를 유지했다. KiCad 넷리스트 기준 부품은 385개에서 452개로 늘었다. 신규 67개, 삭제 0개다. 도면 축소와 심볼 표시 변경은 제외했다.

> **검토용 설계** · [V2 검사 결과](checks/summary.json)에서 ERC 위반은 0건이다. 연결 변경 0건은 R014를 축소하기 전후의 비교 결과다. R013에서 R014로 넘어올 때는 아래와 같이 전기적 연결이 바뀌었다. MOSCATO 실물 핀 매핑, 추가 회로의 데이터시트 대조, Capture 17.2 실기 확인은 남아 있다.

[부품별 대조표 CSV](checks/R013_R014_COMPONENTS.csv) · 기존 부품과 신규 부품의 Capture 페이지, KiCad 시트, 값, 실장 속성, 핀별 넷 변경을 확인할 수 있다. 시트 경로 접두사만 달라진 경우도 원문으로 표시했다.

## 1. Capture 페이지별 변경 내역

**J1614를 찾을 때** · P02에서 L300 뒤의 `VBAT_INT`를 찾고, P14 오른쪽 아래의 J1614로 이동한다. P02에는 점퍼가 없다.

| 페이지 | 이 페이지에서 보이는 변경 | 신규 부품 수 | 연결 상대와 위치 |
|---|---|---:|---|
| [P01](Capture/svg/P01_INPUT_AUX.svg) | 입력·AUX 전원 부품, 값과 연결 유지 | 0 | — |
| [P02](Capture/svg/P02_VBAT_CTRL.svg) | L300 뒤 출력 VBAT → VBAT_INT. C303·C304, R300·R305, U300 핀 14가 같은 넷에 연결됨 | 0 | 전원 선택은 P14 J1614, 부하는 P07 U900 핀 1 |
| [P03](Capture/svg/P03_DIG.svg) | U500 출력과 R506 입력은 VDDI_DIG_INT로 변경. R507 입력은 VDDI_DIG_SRC 유지 | 0 | P14 J1600 |
| [P04](Capture/svg/P04_VDDI_GROUP.svg) | U520 출력과 R526 입력은 VDDI_INT로 변경. R527·R787·R797의 VDDI_SRC 공통 분기는 기존과 동일 | 0 | P14 J1601 |
| [P05](Capture/svg/P05_VCI.svg) | U540 출력과 R546 입력은 VCI_INT로 변경. R547 입력은 VCI_SRC 유지 | 0 | P14 J1602 |
| [P06](Capture/svg/P06_IO_SYS.svg) | U620 출력 SYS_1V8 → PP1V8_INT, U600 출력 VDDIO1V2 → PP1V2_INT. U1300 출력측 전원 변경, J1300·SW1300·R1306 추가 | 3 | 전원 선택은 P14 J1612·J1613. RESET 선택은 이 페이지 J1300 |
| [P07](Capture/svg/P07_ANALOG.svg) | U900 핀 3은 SYS_1V8 → VDDIO1V2, 핀 4는 EN → RESET_N. 전원 출력 4개를 9개로 재구성. R747·R767 분기는 유지 | 0 | P14 J1603~J1611 |
| [P08](Capture/svg/P08_VGH.svg) | 공통 VGH_SRC를 R757·U750의 VGH1_SRC와 R777·U770의 VGH2_SRC로 분리 | 0 | P14 J1605·J1606 |
| [P09](Capture/svg/P09_VGL.svg) | U830 유지, U880·U890·TP890 등 추가. 두 I2C 절연기와 MUX가 모두 이 페이지에 있음 | 18 | 기존 전원·측정 부품은 P16·P17로 이동 |
| [P10](Capture/svg/P10_MCU.svg) | U1100 PB9는 MOS_RESET_N_3V3, 미연결이던 PD0는 MOS_OE_REQ. TP1503·TP1505 변경 | 0 | P06 U1300, P13 U1320 |
| [P11](Capture/svg/P11_USB.svg) | USB 부품, 값과 연결 유지 | 0 | — |
| [P12](Capture/svg/P12_DUT_TEST.svg) | 기존 테스트포인트 9개의 넷 변경. TP1005는 선택 후 VBAT 유지 | 0 | 신규 TP1070~TP1080은 P15 |
| [P13](Capture/svg/P13_MOSCATO_I2C.svg) | J1311 용도를 DUT로 변경. U1310 핀 6의 SYS_1V8 직결을 MOS_OE_1V8 제어로 변경. U1320과 주변 소자 추가 | 5 | P10 PD0, P07 U900 |
| [P14](Capture/svg/P14_SELECT.svg) | 전원 선택 헤더 J1600~J1614 전체가 이 페이지에 있음. J1614는 5행 3열 우측 하단 | 15 | P15 J1620~J1622 |
| [P15](Capture/svg/P15_EXT_DUT.svg) | 외부 입력 J1620~J1622, DUT 직결 J1405와 TP1070~TP1080 추가 | 15 | 선택은 P14 |
| [P16](Capture/svg/P16_VGL1.svg) | 기존 P09 부품 19개를 이동. U800·U810·NT800과 U820·R807을 VGL1 전용으로 구성 | 0 | P09 U830, P14 J1607 |
| [P17](Capture/svg/P17_VGL2.svg) | 기존 P09의 U840·R847 등 8개 이동. U850·U860·NT850 등 11개 추가 | 11 | P09 U880, P14 J1608 |

### VBAT 경로를 따라가는 순서

| 단계 | 위치 | 실제 접점 |
|---|---|---|
| 내부 입력 | P02 → P14 | L300 핀 2 → VBAT_INT → J1614 핀 1 |
| 외부 입력 | P15 → P14 | J1622 핀 9 → EXT_VBAT → J1614 핀 3 |
| 공통 출력 | P14 → P07·P12 | J1614 핀 2 → VBAT → U900 핀 1 및 TP1005 |

J1614의 1–2 또는 2–3 연결은 실물 점퍼 설정이다. 회로도에서 세 핀은 각각 다른 넷이다. **TP1005는 선택된 전압**을 보여준다. 외부 전원을 선택하면 이 지점에서 내부 벅 출력을 확인할 수 없다.

### 테스트포인트 변경

| P12 기존 위치 | 변경 후 넷 | P15 추가 위치 | 추가 넷 |
|---|---|---|---|
| TP1029 | VGH1_SRC | TP1070 | VGH2_SRC |
| TP1033 | VGL1_SRC | TP1071 | VGL2_SRC |
| TP1037 | GND_F1 | TP1072 | GND_F2 |
| TP1038 | RAW_5V_F1 | TP1073 | RAW_5V_F2 |
| TP1039 | F1_3V3 | TP1074 | F2_3V3 |
| TP1049 | PG_F1_3V3 | TP1075 | PG_F2_3V3 |
| TP1061 | I2C3_SDA_F1 | TP1076 | I2C3_SDA_F2 |
| TP1062 | I2C3_SCL_F1 | TP1077 | I2C3_SCL_F2 |
| TP1056 | MOSCATO_RESET_N_1V2 | TP1078 | VGL3_DUT |
| - | — | TP1079 | VDDEL_DUT |
| - | — | TP1080 | VSSEL_DUT |

두 열의 테스트포인트 목록은 서로 독립적이다. P10의 TP1503은 MOS_RESET_N_3V3, TP1505는 MOSCATO_RESET_N_1V2다. P13의 TP1310·TP1311은 DUT SDA·SCL로 명칭이 바뀌고 1.5 mm 테스트 패드 풋프린트가 지정됐다.

## 2. VGL1·2 절연 측정 회로

[P16](Capture/svg/P16_VGL1.svg) · [P17](Capture/svg/P17_VGL2.svg) · [P09](Capture/svg/P09_VGL.svg)

두 전원의 ON/OFF 순서와 전압 대소 관계가 달라져도 각 INA228의 기준 전위가 자기 채널을 따라가도록 절연 전원과 통신 경로를 분리했다.

| 기능 | VGL1 | VGL2 |
|---|---|---|
| AUX_5V에서 절연 5 V 생성 | U800 RFM-0505S | U850 RFM-0505S 신규 |
| 로컬 3.3 V 생성 | U810 TPS7A1633 | U860 TPS7A1633 신규 |
| INA228 / 션트 | U820 / R807 | U840 / R847 |
| I2C 절연 (둘 다 P09) | U830 ISO1641 | U880 ISO1641 신규 |
| 기준 전위 연결 | NT800 ↔ VGL1_SRC | NT850 ↔ VGL2_SRC |
| 로컬 전원 / 리턴 | F1_3V3 / GND_F1 | F2_3V3 / GND_F2 |

각 3.3 V는 해당 GND_F 기준이다. 두 GND_F를 서로 연결하거나 보드 GND와 묶지 않는다. 측정기 접지로도 두 영역이 연결되지 않도록 확인한다.

**P09의 I2C3 운용 계획** · U890(TCA9543A)의 A0·A1은 GND이며 7비트 주소는 0x70이다. VGL1은 0x01, VGL2는 0x02를 쓰고 STOP 후 해당 INA228을 읽는다. 0x00은 양쪽을 해제한다. 한 번에 한 채널만 선택한다. 이는 펌웨어 운용 계획이다. [TI TCA9543A 데이터시트](https://www.ti.com/lit/ds/symlink/tca9543a.pdf)에서 주소와 채널 선택 동작을 확인할 수 있다.

**VGL의 ALERT 넷은 두 개 모두 존재한다.** MCU 인터럽트 입력과 U890의 INT0_N·INT1_N에는 연결되지 않는다. 펌웨어는 I2C3로 채널을 선택해 폴링하는 구성이다.

| 신호 | INA228 및 풀업 | 추가 연결 |
|---|---|---|
| ALERT_VGL1_N | P16 U820 핀 3, R822 10 kΩ → F1_3V3 | P12 TP1069 |
| ALERT_VGL2_N | P17 U840 핀 3, R842 10 kΩ → F2_3V3 | 별도 TP 없음 |

U820·U840의 핀 7은 각각 GND_F1·GND_F2이며, 핀 8(VBUS)은 두 채널 모두 보드 GND에 연결되어 있다. 음전압 운용 범위 검토 시 두 핀을 구분한다.

- 공통 I2C3 풀업 R894·R895는 4.7 kΩ이다.
- CH0 R830·R831은 2.2 → 4.7 kΩ으로 변경했다. CH1 R880·R881은 4.7 kΩ으로 추가했다.
- P09 절연기 반대편의 R832·R833 및 R882·R883은 각각 F1_3V3 및 F2_3V3로 연결된 2.2 kΩ 풀업이다.
- P09 TP890에서 MUX_RST_N을 확인한다. P15 TP1070~TP1080은 VGH2·VGL2, 두 번째 절연 영역과 DUT 직결 출력을 확인하는 지점이다.

## 3. MOSCATO RESET과 I2C

### RESET 선택 · [P06](Capture/svg/P06_IO_SYS.svg) · [P10](Capture/svg/P10_MCU.svg)

기존 1.8 V EN 경로를 Active Low RESET_N으로 변경했다. 별도 DDI RESET은 계속 제외한다.

| J1300 | 제어 경로 | 동작 |
|---|---|---|
| 1–2 | U1100 PB9(48번) → U1300 → R1302 47 Ω → MCU_RESET_N_1V2 | MCU가 Low로 리셋을 걸고 High로 해제 |
| 2–3 | MAN_RESET_N → SW1300 / R1306 10 kΩ | 누르면 GND, 놓으면 VDDIO1V2로 풀업 |

P06 J1300의 공통 2번은 MOSCATO_RESET_N_1V2다. U1300의 출력측 전원과 C1301을 VDDIO1V2로 옮겼다. 수동 모드에서는 전원 안정화까지 스위치를 누르는 운용을 전제로 한다. MOSCATO의 내부 100 kΩ 풀다운과 외부 100 kΩ 풀업은 사용자 제공 조건이다. RESET 해제 전압과 최소 유지 시간은 미확정이다.

### Master 선택 · [P13](Capture/svg/P13_MOSCATO_I2C.svg) · [P10](Capture/svg/P10_MCU.svg)

| 모드 | 점퍼 연결 | 경로 |
|---|---|---|
| MCU | J1310 ↔ J1312 | PB10 SCL·PB11 SDA → I2C2 → U1310(TCA9406) → 1.8 V |
| DUT | J1311 ↔ J1312 | DUT의 1.8 V SDA·SCL을 MOSCATO로 직접 연결 |

세 헤더 모두 1번 SDA, 2번 GND, 3번 SCL이다. **J1312에는 한 Master만 연결한다.** PD0(38번)의 MOS_OE_REQ는 신규 U1320(SN74AXC1T45)을 거쳐 U1310의 MOS_OE_1V8로 전달된다. R1320·R1321은 각각 10 kΩ 풀다운이다. MCU 모드에서는 양쪽 전원이 안정된 뒤 OE를 활성화한다.

| 위치 | 변경 및 전제 |
|---|---|
| MCU 3.3 V | R1310·R1311을 2.2 → 4.7 kΩ으로 변경 |
| MOSCATO 1.8 V | 사용자 제공 조건인 1 kΩ 실장을 전제로 R1312·R1313 2.2 kΩ은 미실장(DNP) |
| DUT 1.8 V | 사용자 제공 조건인 2.2 kΩ 실장 유지 |

DUT 모드에서 각 신호선의 외장 풀업은 1,000 × 2,200 ÷ (1,000 + 2,200) ≈ **688 Ω**이다. Low가 0 V에 가까울 때 약 2.62 mA가 흐르는 계산이다. 실제 1 MHz 가능 여부는 각 소자의 Low 구동 능력, 배선 용량, 상승시간을 확인해야 한다.

## 4. MOSCATO 인터페이스와 전원 선택

[P07](Capture/svg/P07_ANALOG.svg) · [P14](Capture/svg/P14_SELECT.svg) · [P15](Capture/svg/P15_EXT_DUT.svg)

U900은 기능을 나타내는 임시 심볼이다. 실제 MOSCATO 회로를 합칠 때 **넷 이름으로 대조**하고 U900의 번호를 실물 핀 번호로 사용하지 않는다.

| MOSCATO 입력 및 신호 | 연결 넷 |
|---|---|
| VBAT / PP1V8 / PP1V2 | VBAT / SYS_1V8 / VDDIO1V2 |
| RESET_N / GND | MOSCATO_RESET_N_1V2 / GND |
| SDA / SCL | MOSCATO_SDA_1V8 / MOSCATO_SCL_1V8 |

**P14 J1600~J1614** · 1–2는 기본 내부 공급, 2–3은 외부 공급이다. 2번이 부하 쪽이다. 모든 공급원을 끈 상태에서 점퍼를 변경한다. P15의 외부 입력 표기의 마지막 숫자는 헤더 핀 번호다. 각 바로 다음 짝수 핀은 보드 GND다.

| 선택 | 1번 내부 공급 | 2번 부하 | 3번 외부 입력 / 헤더 |
|---|---|---|---|
| J1600 | VDDI_DIG_INT | VDDI_DIG_SRC | EXT_VDDI_DIG / J1620 핀 1 |
| J1601 | VDDI_INT | VDDI_SRC | EXT_VDDI / J1620 핀 3 |
| J1602 | VCI_INT | VCI_SRC | EXT_VCI / J1620 핀 5 |
| J1603 | MOS_AVDDH1 | AVDDH1_SRC | EXT_AVDDH1 / J1620 핀 7 |
| J1604 | MOS_AVDDH2 | AVDDH2_SRC | EXT_AVDDH2 / J1620 핀 9 |
| J1605 | MOS_VGH1 | VGH1_SRC | EXT_VGH1 / J1621 핀 1 |
| J1606 | MOS_VGH2 | VGH2_SRC | EXT_VGH2 / J1621 핀 3 |
| J1607 | MOS_VGL1 | VGL1_SRC | EXT_VGL1 / J1621 핀 5 |
| J1608 | MOS_VGL2 | VGL2_SRC | EXT_VGL2 / J1621 핀 7 |
| J1609 | MOS_VGL3 | VGL3_DUT | EXT_VGL3 / J1621 핀 9 |
| J1610 | MOS_VDDEL | VDDEL_DUT | EXT_VDDEL / J1622 핀 1 |
| J1611 | MOS_VSSEL | VSSEL_DUT | EXT_VSSEL / J1622 핀 3 |
| J1612 | PP1V8_INT | SYS_1V8 | EXT_PP1V8 / J1622 핀 5 |
| J1613 | PP1V2_INT | VDDIO1V2 | EXT_PP1V2 / J1622 핀 7 |
| J1614 | VBAT_INT | VBAT | EXT_VBAT / J1622 핀 9 |

VDDI는 J1601 뒤에서 VDDI·LPDP·OSC로, AVDDH2는 J1604 뒤에서 S/O·GM으로 나뉜다. 각 분기에는 별도 션트와 INA228이 있다. VGH1·2와 VGL1·2는 개별 입력이다. **VGL3·VDDEL·VSSEL은 전류 측정을 생략**하고 P15 J1405로 내보낸다. J1405의 1번은 VDDEL_DUT, 3번은 VSSEL_DUT, 5번은 VGL3_DUT이며 짝수 핀은 GND다.

## 5. 유지한 설계와 검토 순서

기존 MCU와 I2C 3개, 12채널 INA228 측정, FB 분압값을 유지했다. P03~P05의 내부 LDO 피드백은 선택 점퍼 **앞단**의 INT 출력을 읽는다. 점퍼 접점과 션트의 전압 강하는 보상되지 않는다. 외부 입력 모드에서는 외부 전원 설정이 부하 전압을 결정한다.

| 전원 | 실장 FB / 미실장 | 션트 | 내부 경로 |
|---|---|---|---|
| DIG | R506 / R505 | R507 5 Ω | U500 → P14 J1600 → R507 |
| VDDI 주 분기 | R526 / R525 | R527 20 Ω | U520 → P14 J1601 → R527 |
| VCI | R546 / R545 | R547 100 Ω | U540 → P14 J1602 → R547 |

### 제작 전 확인 목록

- [ ] [P16](Capture/svg/P16_VGL1.svg) · [P17](Capture/svg/P17_VGL2.svg) — 개별 ON/OFF, 전압 역전, 외부 −12 V 조건에서 절연 전원과 INA228 입력 범위 확인
- [ ] [P09](Capture/svg/P09_VGL.svg) — I2C3 분기 풀업, MUX 선택 순서와 펌웨어 폴링 확인
- [ ] [P06](Capture/svg/P06_IO_SYS.svg) — RESET 임계전압, 전원 순서, 수동·MCU 모드별 최소 유지 시간 확인
- [ ] [P13](Capture/svg/P13_MOSCATO_I2C.svg) — OE 초기 상태, DUT 모드 합성 풀업과 1 MHz 파형 검토
- [ ] [P14](Capture/svg/P14_SELECT.svg) · [P15](Capture/svg/P15_EXT_DUT.svg) — 외부 역급전, 극성, VBAT 1 A 점퍼·헤더 정격과 접촉저항 검토
- [ ] [P07](Capture/svg/P07_ANALOG.svg) — 실제 MOSCATO 포트, 기존 풀업 및 풋프린트 대조

### 대조 범위

R013·R014 V2의 KiCad 루트 회로도에서 넷리스트를 다시 생성하고 각 버전의 Capture EDIF 계층 포트와 핀 연결을 대조했다. R013은 385개 부품·1,058핀, R014 V2는 452개 부품·1,268핀으로 각 버전에서 두 형식이 일치했다. 페이지는 EDIF에서 부품 인스턴스가 속한 시트 기준이다. 외부 장비와 MOSCATO 내부 부품, 실물 점퍼 상태, 펌웨어 동작은 이 대조에 포함되지 않는다.

검증 자료 · [V2 넷리스트](checks/native.xml) · [KiCad ERC](checks/erc.json) · [Capture 배치 검사](checks/capture.json)
