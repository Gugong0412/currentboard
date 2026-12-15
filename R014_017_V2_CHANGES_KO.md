# R2 회로 변경 내역과 검토 순서

**2026-12-15 · KiCad R013 → R014 · Capture 016 → 017 V2**

핵심 변경은 **VGL 두 채널의 절연 측정 회로 분리**, **MOSCATO 제어 신호 변경**, **15개 전원별 내부·외부 선택 추가**다. 측정 채널은 12개를 유지했다. KiCad 넷리스트 기준 부품은 385개에서 452개로 늘었다. 신규 67개, 삭제 0개다. 도면 축소와 심볼 표시 변경은 제외했다.

> **검토용 설계** · [V2 검사 결과](checks/summary.json)에서 ERC 위반은 0건이다. 연결 변경 0건은 R014를 축소하기 전후의 비교 결과다. R013에서 R014로 넘어올 때는 아래와 같이 전기적 연결이 바뀌었다. MOSCATO 실물 핀 매핑, 추가 회로의 데이터시트 대조, Capture 17.2 실기 확인은 남아 있다.

## 1. 페이지별 변경 지도

페이지를 누르면 해당 Capture 회로도가 열린다. ZIP에서는 압축을 모두 풀고 [START.html](START.html)에서 같은 페이지 번호를 선택할 수 있다.

| 페이지 | 변경 사항 | 먼저 확인할 부분 |
|---|---|---|
| [P02](Capture/svg/P02_VBAT_CTRL.svg) | VBAT 벅 출력과 부하 사이에 J1614 추가 | 1 A 조건의 접점 전압 강하 |
| [P03](Capture/svg/P03_DIG.svg) | DIG 내부 LDO 출력과 측정 입력 분리 | J1600과 R506 위치 |
| [P04](Capture/svg/P04_VDDI_GROUP.svg) | VDDI 공통 전원 선택 후 세 채널 분기 | J1601과 R527·R787·R797 |
| [P05](Capture/svg/P05_VCI.svg) | VCI 내부 LDO 출력과 측정 입력 분리 | J1602와 R546 위치 |
| [P06](Capture/svg/P06_IO_SYS.svg) | RESET 1.2 V 변환, 수동 선택, PP1V8·PP1V2 전원 선택 | U1300, J1300, SW1300 |
| [P07](Capture/svg/P07_ANALOG.svg) | U900 전원·제어 포트 재구성 | AVDDH2 공통 입력과 두 션트 |
| [P08](Capture/svg/P08_VGH.svg) | VGH1·VGH2 입력 독립화 | VGH1_SRC와 VGH2_SRC |
| [P09](Capture/svg/P09_VGL.svg) | I2C3에 VGL 채널 선택용 MUX 추가 | U890 주소와 채널 선택 |
| [P10](Capture/svg/P10_MCU.svg) | PB9 기능 변경, PD0에 OE 제어 할당 | 부팅 직후 GPIO 상태 |
| [P13](Capture/svg/P13_MOSCATO_I2C.svg) | MCU 또는 DUT를 MOSCATO Master로 선택 | J1310~J1312, 풀업, OE |
| [P14](Capture/svg/P14_SELECT.svg) | 15개 전원별 3핀 선택 점퍼 추가 | 1–2 내부, 2–3 외부 |
| [P15](Capture/svg/P15_EXT_DUT.svg) | 외부 전원 입력 3개와 DUT 직결 헤더 추가 | 홀수 핀 전원, 짝수 핀 GND |
| [P16](Capture/svg/P16_VGL1.svg) | VGL1 전용 절연 전원과 통신 | NT800, GND_F1 |
| [P17](Capture/svg/P17_VGL2.svg) | VGL2 전용 절연 전원과 통신 | NT850, GND_F2 |

## 2. VGL1·2 절연 측정 회로

[P16](Capture/svg/P16_VGL1.svg) · [P17](Capture/svg/P17_VGL2.svg) · [P09](Capture/svg/P09_VGL.svg)

두 전원의 ON/OFF 순서와 전압 대소 관계가 달라져도 각 INA228의 기준 전위가 자기 채널을 따라가도록 절연 전원과 통신 경로를 분리했다.

| 기능 | VGL1 | VGL2 |
|---|---|---|
| AUX_5V에서 절연 5 V 생성 | U800 RFM-0505S | U850 RFM-0505S 신규 |
| 로컬 3.3 V 생성 | U810 TPS7A1633 | U860 TPS7A1633 신규 |
| INA228 / 션트 | U820 / R807 | U840 / R847 |
| I2C 절연 | U830 ISO1641 | U880 ISO1641 신규 |
| 기준 전위 연결 | NT800 ↔ VGL1_SRC | NT850 ↔ VGL2_SRC |
| 로컬 전원 / 리턴 | F1_3V3 / GND_F1 | F2_3V3 / GND_F2 |

각 3.3 V는 해당 GND_F 기준이다. 두 GND_F를 서로 연결하거나 보드 GND와 묶지 않는다. 측정기 접지로도 두 영역이 연결되지 않도록 확인한다.

**I2C3 선택 순서** · U890(TCA9543A)의 A0·A1은 GND이며 7비트 주소는 0x70이다. VGL1은 0x01, VGL2는 0x02를 쓰고 STOP 후 해당 INA228을 읽는다. 0x00은 양쪽을 해제한다. 한 번에 한 채널만 선택한다. VGL1·2는 전용 ALERT 배선 없이 폴링을 유지하며 펌웨어에 채널 선택 절차가 필요하다.

- 공통 I2C3 풀업 R894·R895는 4.7 kΩ이다.
- CH0 R830·R831은 2.2 → 4.7 kΩ으로 변경했다. CH1 R880·R881은 4.7 kΩ으로 추가했다.
- TP890에서 MUX_RST_N을 확인한다. TP1070~TP1080은 VGH2·VGL2, 두 번째 절연 영역과 DUT 직결 출력을 확인하는 지점이다.

## 3. MOSCATO RESET과 I2C

### RESET 선택 · [P06](Capture/svg/P06_IO_SYS.svg) · [P10](Capture/svg/P10_MCU.svg)

기존 1.8 V EN 경로를 Active Low RESET_N으로 변경했다. 별도 DDI RESET은 계속 제외한다.

| J1300 | 제어 경로 | 동작 |
|---|---|---|
| 1–2 | U1100 PB9(48번) → U1300 → R1302 47 Ω → MCU_RESET_N_1V2 | MCU가 Low로 리셋을 걸고 High로 해제 |
| 2–3 | MAN_RESET_N → SW1300 / R1306 10 kΩ | 누르면 GND, 놓으면 VDDIO1V2로 풀업 |

공통 2번은 MOSCATO_RESET_N_1V2다. U1300의 출력측 전원과 C1301을 VDDIO1V2로 옮겼다. 수동 모드에서는 전원 안정화까지 스위치를 누르는 운용을 전제로 한다. MOSCATO의 내부 100 kΩ 풀다운과 외부 100 kΩ 풀업은 사용자 제공 조건이다. RESET 해제 전압과 최소 유지 시간은 미확정이다.

### Master 선택 · [P13](Capture/svg/P13_MOSCATO_I2C.svg) · [P10](Capture/svg/P10_MCU.svg)

| 모드 | 점퍼 연결 | 경로 |
|---|---|---|
| MCU | J1310 ↔ J1312 | PB10 SCL·PB11 SDA → I2C2 → U1310(TCA9406) → 1.8 V |
| DUT | J1311 ↔ J1312 | DUT의 1.8 V SDA·SCL을 MOSCATO로 직접 연결 |

세 헤더 모두 1번 SDA, 2번 GND, 3번 SCL이다. **J1312에는 한 Master만 연결한다.** PD0(38번)의 MOS_OE_REQ는 신규 U1320(SN74AXC1T45)을 거쳐 U1310의 MOS_OE_1V8로 전달된다. R1320·R1321은 각각 10 kΩ 풀다운이다. MCU 모드에서는 양쪽 전원이 안정된 뒤 OE를 활성화한다.

| 위치 | 변경 및 전제 |
|---|---|
| MCU 3.3 V | R1310·R1311을 2.2 → 4.7 kΩ으로 변경 |
| MOSCATO 1.8 V | 기존 1 kΩ 실장을 전제로 R1312·R1313 2.2 kΩ은 미실장(DNP) |
| DUT 1.8 V | 기존 2.2 kΩ 실장 유지 |

DUT 모드에서 각 신호선의 외장 풀업은 1,000 × 2,200 ÷ (1,000 + 2,200) ≈ **688 Ω**이다. Low가 0 V에 가까울 때 약 2.62 mA가 흐르는 계산이다. 실제 1 MHz 가능 여부는 각 소자의 Low 구동 능력, 배선 용량, 상승시간을 확인해야 한다.

## 4. MOSCATO 인터페이스와 전원 선택

[P07](Capture/svg/P07_ANALOG.svg) · [P14](Capture/svg/P14_SELECT.svg) · [P15](Capture/svg/P15_EXT_DUT.svg)

U900은 기능을 나타내는 임시 심볼이다. 실제 MOSCATO 회로를 합칠 때 **넷 이름으로 대조**하고 U900의 번호를 실물 핀 번호로 사용하지 않는다.

| MOSCATO 입력 및 신호 | 연결 넷 |
|---|---|
| VBAT / PP1V8 / PP1V2 | VBAT / SYS_1V8 / VDDIO1V2 |
| RESET_N / GND | MOSCATO_RESET_N_1V2 / GND |
| SDA / SCL | MOSCATO_SDA_1V8 / MOSCATO_SCL_1V8 |

**J1600~J1614** · 1–2는 기본 내부 공급, 2–3은 외부 공급이다. 2번이 부하 쪽이다. 모든 공급원을 끈 상태에서 점퍼를 변경한다. 아래 외부 입력 표기의 마지막 숫자는 헤더 핀 번호다. 각 바로 다음 짝수 핀은 보드 GND다.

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

VDDI는 J1601 뒤에서 VDDI·LPDP·OSC로, AVDDH2는 J1604 뒤에서 S/O·GM으로 나뉜다. 각 분기에는 별도 션트와 INA228이 있다. VGH1·2와 VGL1·2는 개별 입력이다. **VGL3·VDDEL·VSSEL은 전류 측정을 생략**하고 J1405로 내보낸다. J1405의 1번은 VDDEL_DUT, 3번은 VSSEL_DUT, 5번은 VGL3_DUT이며 짝수 핀은 GND다.

## 5. 유지한 설계와 검토 순서

기존 MCU와 I2C 3개, 12채널 INA228 측정, FB 분압값을 유지했다. 내부 LDO 피드백은 선택 점퍼 **앞단**의 INT 출력을 읽는다. 점퍼 접점과 션트의 전압 강하는 보상되지 않는다. 외부 입력 모드에서는 외부 전원 설정이 부하 전압을 결정한다.

| 전원 | 실장 FB / 미실장 | 션트 | 내부 경로 |
|---|---|---|---|
| DIG | R506 / R505 | R507 5 Ω | U500 → J1600 → R507 |
| VDDI 주 분기 | R526 / R525 | R527 20 Ω | U520 → J1601 → R527 |
| VCI | R546 / R545 | R547 100 Ω | U540 → J1602 → R547 |

### 제작 전 확인 목록

- [ ] [P16](Capture/svg/P16_VGL1.svg) · [P17](Capture/svg/P17_VGL2.svg) — 개별 ON/OFF, 전압 역전, 외부 −12 V 조건에서 절연 전원과 INA228 입력 범위 확인
- [ ] [P09](Capture/svg/P09_VGL.svg) — I2C3 분기 풀업, MUX 선택 순서와 펌웨어 폴링 확인
- [ ] [P06](Capture/svg/P06_IO_SYS.svg) — RESET 임계전압, 전원 순서, 수동·MCU 모드별 최소 유지 시간 확인
- [ ] [P13](Capture/svg/P13_MOSCATO_I2C.svg) — OE 초기 상태, DUT 모드 합성 풀업과 1 MHz 파형 검토
- [ ] [P14](Capture/svg/P14_SELECT.svg) · [P15](Capture/svg/P15_EXT_DUT.svg) — 외부 역급전, 극성, VBAT 1 A 점퍼·헤더 정격과 접촉저항 검토
- [ ] [P07](Capture/svg/P07_ANALOG.svg) — 실제 MOSCATO 포트, 기존 풀업 및 풋프린트 대조

검증 자료 · [V2 넷리스트](checks/native.xml) · [KiCad ERC](checks/erc.json) · [Capture 배치 검사](checks/capture.json)
