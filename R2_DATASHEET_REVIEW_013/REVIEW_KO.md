# KiCad013 / Capture016 — Application 및 R·C 검토 보고서

**판정: 제작 승인 보류.** 현재 연결과 명목값에서 확인한 일관성은 있지만, 구매 사양·전압 오차·전원/열 예산·펌웨어 timing·PCB 조건이 닫히지 않았다. 이 보고서는 검토 결과이며 회로 변경 지시서가 아니다. B04~B06 분압 저항 16개가 변경되었으며 12채널과 펌웨어 정의는 유지했다.

**계산 근거 보강판** · 2부의 각 블록에서 계산식, 부품값 대입, 선정 이유와 한계, 근거를 함께 볼 수 있다. [전체 계산표](BLOCK_CALCULATIONS.csv)에서 부품 번호로 검색할 수 있다.

**정정** · 이전 보고서에서 B02·B03 기동 시간에 FB 전압 0.8 V를 적용했다. [TPS62130A p.16 식 10](../R2_DATASHEET_REVIEW_008/sources/tps62130a.pdf#page=16)의 SS/TR 기준은 1.25 V이므로 3.3 nF에서 1.056 ms를 **1.650 ms**로 정정한다. 회로의 C205·C305 값은 그대로다.

## 읽는 순서와 범위

1. **Application 적합성:** B1–B15에서 전원/기준점, IC pin, feedback, NC, 보호·통신 구조를 검토한다.
2. **R·C 값의 목적 적합성:** 같은 블록 순서로 설정값·계산·오차·열·측정 영향을 검토한다.

KiCad R013과 Capture016 기준이다. [PCB 배치도](../R2_REPAIRED_013/svg/DDI_Phase2_2_R2-PCB_GUIDE.svg) · [배선 지침](../R2_REPAIRED_013/PCB_DRAWING_GUIDE_KO.html) · [Capture 전체 계층](../R2_CAPTURE_MCU_016/reference/after/ROOT.svg)

KiCad 10.0.7에서 가이드 포함 38시트 ERC 0건, 자동 검증 8,599건 통과. 통합 EDIF는 ROOT와 기능 13페이지이며 385개 부품과 1,058핀을 확인했다. CIS 17.2 실제 import와 하드웨어 시험은 미완료다. MOSCATO 내부는 사용자 작성 범위다.

명목 계산은 조건을 명시한 screening이다. “조건부 유지”는 실물 동작 보장이 아니다. 전체 부품 표는 연결·값 추적용이며 모든 저항/커패시터 구매품의 개별 제조사 qualification을 마쳤다는 뜻이 아니다.

## 적용한 사용자 조건

- 평균 측정은 전원 안정화 후부터 종료 전까지, sleep 포함. sleep≈0은 전원 OFF가 아니다.
- DUT 목표는 DIG 1.24 V, VDDI 1.8 V, VCI 3.0 V다. SRC 설정은 각각 1.248 V / 1.81008 V / 3.01496 V다. DIG·VCI에 DUT 측 2.2 µF가 각각 있다. 전환 순간 ±10 mV는 필수 조건에서 제외했다.
- 점퍼 약10cm + 미상 DUT routing, VRR120Hz 또는1Hz. 평균 전류를 peak 전류로 대체하지 않는다.
- 12채널·VGL polling·MCU3개 I²C·MOSCATO1.8V interface·DDI RESET 삭제 기준 유지.

## 우선 확인할 항목

| ID | 영역 | 항목 | 닫기 위해 필요한 것 | 현재 제안 |
| --- | --- | --- | --- | --- |
| H01 | 구매/PCB | R507 5Ω 및 기타 미확정 MPN | 실제 제조사·공차·TCR·pulse/derating 사양 확보 | 승인된5Ω 값 유지; 임의 대체하지 않음 |
| H02 | 전원 정확도 | B04~B06 분압 변경 적용 완료 · 실측 대기 | 슬립과 동작 상태에서 SRC 및 DUT 전압, LPDP·OSC 동시 부하와 5 mA 미만의 정확도를 확인한다. | 하단 10 kΩ, DIG 1.248 V, VDDI 1.81008 V, VCI 3.01496 V. R506·526·546 실장. |
| H03 | 입력 보호 | TVS + OVP +17V buck 협조 | 예상 surge waveform·차단 지연·clamp 전압 검증 | 현재 정상12V 동작과 surge 합격을 구분 |
| H04 | 구매/PCB | MLCC 유효 용량 / 인덕터 / 열 | DC bias curve, ESR, Isat, 최대 부하와 PCB 열조건 확보 | 명목 용량만으로 안정성 확정 금지 |
| H05 | 펌웨어 | G0B1 3버스와 INA SDA strap | TIMINGR·AF·Fm+·추가100ns hold·UCPD 초기화 검증 | 회로 수정 없이 먼저 firmware 검증 가능 |
| H06 | 펌웨어 | DIG100µA ALERT | activity 알림인지 과전류 fault인지 의미 결정 | 현재 threshold를 하드웨어 결함으로 단정하지 않음 |
| H07 | 측정 | charge 평균 / near-zero 오차 | 시간창·overflow·단위·timebase·영점 보정과 누설 예산 | 정상+sleep 포함, startup/shutdown 제외 |
| H08 | 사용조건 | VBAT 0→1 A 과도응답과 MOSCATO 허용 전압 | 평균값 외 최대 순간·허용전압·부하 예산 확보 | MOSCATO 내부회로는 사용자 작성 |
| H09 | PCB | Kelvin / floating / USB / crystal | 실제 copper, isolation, return, crystal 부하/시동 검토 | 회로 연결검사와 PCB 적합성 구분 |
| H10 | 인터페이스 | MOSCATO1MHz jumpers | 케이블 capacitance·외부 pullup·VOL·OFF-state 확인 | 필요 시400kHz부터 검증; 속도 변경은 논의 |

# 1. Datasheet application 대조

## B1 · 12V 입력 보호

**조건부: 정상 12V 연결은 일관됨. 과도 입력 보호 협조는 제작 전 검토 필요.**

U100 TPS26600의 IN 1·2와 OUT 15·16, RTN 8 및 EP 17, 시스템 GND 9를 구분한 연결이다. MODE 6은 RTN으로 연결되어 active current limiting + auto-retry이다. 전자식 차단 후 영구 OFF로 해석하면 안 된다. SHDN은 내부 기본 동작에 맡긴 NC 구성이다.

UVLO·OVP·ILIM·dVdT 소자는 RTN 기준이다. PWR_RTN은 내부 보호 FET 기준점으로 보드 GND와 임의로 단락하지 않는다. FLT는 open-drain이므로 MCU 전압인 CTRL_3V3에 R104 10k로 풀업한 구성이 맞다.

J100의 switch 접점 3은 미사용이다. 실제 잭 도면과 플러그 극성 확인은 조립 검사 항목으로 유지한다. PWR_FLAG는 ERC용 가상 심볼이며 실물 부품·전원 공급 기능이 아니다.

근거: [TPS2660 / SLVSDG2G](https://www.ti.com/lit/ds/symlink/tps2660.pdf) — §6, §7.5, §9.3, application/layout · [Same Sky PJ-102AH](https://www.sameskydevices.com/product/resource/pj-102ah.pdf) — mechanical/pin drawing

회로 참조: [P01_INPUT_AUX](../R2_CAPTURE_MCU_016/reference/after/P01_INPUT_AUX.svg)

## B2 · AUX 5V buck

**조건부 유지: 분압값은 맞음. 총부하·인덕터·MLCC 구매 사양 확정 필요.**

U200의 AVIN/PVIN, PGND/AGND/EP, SW 1·2·3 묶음과 VOS=AUX_5V가 맞물린다. FSW·DEF=GND, EN=입력으로 상시 기동한다. PG는 CTRL_3V3 풀업이다.

L200 2.2µH와 C203/C204 22µF×2는 출력 LC이다. VOS·FB는 SW 노이즈와 분리해 출력 커패시터에서 취하는 배치가 필요하다.

근거: [TPS6213x / SLVSAG7F](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) — §9.2.2, Table 9-2, layout

회로 참조: [P01_INPUT_AUX](../R2_CAPTURE_MCU_016/reference/after/P01_INPUT_AUX.svg)

## B3 · VBAT 3.8V buck

**조건부 유지: 값 설정은 일관됨. VBAT 최대 1 A 가정. 허용 강하와 과도응답은 미확정.**

U300은 U200과 같은 계열 연결이며 EN은 MCU 제어, R304 100k로 기본 OFF이다. PG는 출력 정상 범위를 나타내는 open-drain 신호이며 정밀 전압계가 아니다.

R305는 VBAT와 GND 사이 bleeder이다. EN OFF 후 잔류 전하 방전과 무부하 상태를 보조하며, 이 저항이 없으면 동작하지 않는다는 뜻은 아니다.

근거: [TPS6213x / SLVSAG7F](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) — §9.2.2, Table 9-2, layout

회로 참조: [P02_VBAT_CTRL](../R2_CAPTURE_MCU_016/reference/after/P02_VBAT_CTRL.svg)

## B4 · CTRL 3.3V

**검토 필요: 연결은 일관됨. 저부하 FB 정확도와 CTRL 총전류·열 예산 확정 필요.**

U400 TPS7A90은 AUX_5V에서 3.3V를 만든다. 12V는 이 LDO 입력 범위 밖이므로 5V 사용은 적절하다. OUT·IN 복수 핀과 EP/GND 연결, SS_CTRL=GND, EN=AUX_5V 구성을 확인했다.

PG R404 10k 풀업, NR/SS C405 100nF, C406 100pF DNP이다. DNP feedforward는 안정성 필수 누락으로 판정하지 않는다.

근거: [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3

회로 참조: [P02_VBAT_CTRL](../R2_CAPTURE_MCU_016/reference/after/P02_VBAT_CTRL.svg)

## B5 · DIG / VDDI / VCI

**유지 제안: 승인된 SRC feedback/5Ω 구조. 구매 부품·DUT 허용 범위 및 peak 전류 확정은 필요.**

현재 실장은 DIG R505 DNP/R506 FIT, VDDI R525 DNP/R526 FIT, VCI R545 DNP/R546 FIT이다. 세 레일 모두 SRC feedback이다. DUT remote feedback으로 읽으면 안 된다.

DIG R507=5Ω, VDDI R527=20Ω, VCI R547=100Ω이다. SRC 출력 커패시터와 DUT의 2.2µF는 션트로 분리된다. DUT-side feedback 루프는 현재 구성에 포함되지 않는다.

SRC feedback은 케이블·DUT 커패시터를 원격 제어 루프에 직접 넣는 부담을 줄이지만 load-step 오차와 release overshoot까지 증명하지 않는다. LDO가 전류를 능동적으로 sink하지 않는 점도 남는다.

근거: [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3 · [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10

회로 참조: [P03_DIG](../R2_CAPTURE_MCU_016/reference/after/P03_DIG.svg) · [P04_VDDI_GROUP](../R2_CAPTURE_MCU_016/reference/after/P04_VDDI_GROUP.svg) · [P05_VCI](../R2_CAPTURE_MCU_016/reference/after/P05_VCI.svg)

## B6 · IO 1.2V / SYS 1.8V

**조건부 유지: 값 설정 일관됨. MOSCATO 부하와 열 예산 필요.**

U600/U620 TPS7A90의 공통 application은 B4/B5와 같다. SYS_1V8은 MOSCATO I²C 저전압측과 enable translator에도 공급된다. MOSCATO 내부 부하가 없어 총전류는 확정하지 않았다.

근거: [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3

회로 참조: [P06_IO_SYS](../R2_CAPTURE_MCU_016/reference/after/P06_IO_SYS.svg)

## B7 · 양전압 10채널 측정

**검토 필요: 입력·주소 원리는 일관됨. 타이밍·ALERT 의도·평균 알고리즘과 오차 예산 확정 필요.**

U700–U790 IN+는 SRC, IN−는 DUT Kelvin sense이며 VBUS는 SRC이다. ADC_CONFIG MODE A는 continuous shunt-only이므로 전압·power 레지스터가 계속 갱신된다고 가정하면 안 된다.

Rxx0/Rxx1=0Ω FIT, Cxx1=1nF DNP: 현재 차동 입력 필터는 없다. VS의 100nF+1µF는 전원 decoupling이지 차동 입력 필터가 아니다. 필터 추가는 파형·오차 요구를 확인한 뒤 논의할 변경이다.

A0/A1의 SDA strap은 INA228에서 허용되는 주소 선택이다. 그러나 SDA를 strap에 쓴 채널은 주소 MSB 관련 추가 100ns hold 조건을 만족해야 한다. GPIO 배치가 맞다는 것과 MCU TIMINGR 검증은 다르다.

ALERT와 polling은 데이터를 읽는 방법이고 charge accumulation은 적산 방식이다. ALERT가 없는 채널도 charge 기반 평균 계산 가능하다. 현재 DIG SOVL=100은 약100µA이므로 active 구간에서 넘을 수 있다. 의도가 activity 검출인지 fault 차단인지 먼저 정해야 한다.

근거: [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10 · [TI I²C Bus Pullup Resistor Calculation](https://www.ti.com/lit/an/slva689a/slva689a.pdf) — p.3 식 5 및 상승시간 표

회로 참조: [P03_DIG](../R2_CAPTURE_MCU_016/reference/after/P03_DIG.svg) · [P04_VDDI_GROUP](../R2_CAPTURE_MCU_016/reference/after/P04_VDDI_GROUP.svg) · [P05_VCI](../R2_CAPTURE_MCU_016/reference/after/P05_VCI.svg) · [P07_ANALOG](../R2_CAPTURE_MCU_016/reference/after/P07_ANALOG.svg) · [P08_VGH](../R2_CAPTURE_MCU_016/reference/after/P08_VGH.svg)

## B8 · VGL 절연 측정

**조건부: floating 구조 일관됨. VGL 전압 범위·bus capacitance·기동 사양 필요.**

GND_F는 VGL_SRC에 연결되는 floating 기준이다. 시스템 GND로 합치면 안 된다. U820/U840 IN+=DUT, IN−=SRC로 음전원 부하 전류의 부호를 맞추며 VBUS=system GND이다. 음전압 크기는 INA228의 허용 입력 범위 안이어야 한다.

RFM0505S → TPS7A1633 → INA228/ISO1641의 절연측을 공급한다. ISO1641 side1은 MCU, side2는 floating 영역이다. SCL 전달 방향 때문에 임의 clock-stretch 확장 장치에 일반 양방향 절연기처럼 쓰지 않는다.

VGL1/2 ALERT는 MCU에 연결하지 않는 polling 구성을 유지한다. I²C3 주소 0x40/0x41은 I²C1의 같은 주소와 충돌하지 않는다.

근거: [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10 · [ISO164x / SLLSFC2D](https://www.ti.com/lit/ds/symlink/iso1641.pdf) — Table 5-1, §6, §8–10 · [TPS7A16 / SBVS171F](https://www.ti.com/lit/ds/symlink/tps7a16.pdf) — pin functions, §7, §8–10 · [RECOM RFM / Rev.0/2018](https://recom-power.com/pdf/Econoline/RFM.pdf) — p.1–4 · [TI I²C Bus Pullup Resistor Calculation](https://www.ti.com/lit/an/slva689a/slva689a.pdf) — p.3 식 5 및 상승시간 표

회로 참조: [P09_VGL](../R2_CAPTURE_MCU_016/reference/after/P09_VGL.svg)

## B9 · MOSCATO 내부 PMIC

**범위 제외: 내부 회로는 미검토. 외부 인터페이스는 B3/B6/B13에서 검토.**

U900은 placeholder이다. 회사 보안 회로를 추정하거나 내부 application 적합 판정을 내리지 않았다. 사용자가 별도로 작성할 범위이다.

근거: 현재 source contract / 제조사 IC application 대상 아님

회로 참조: [ROOT](../R2_CAPTURE_MCU_016/reference/after/ROOT.svg)

## B10 · 측정 테스트 포인트

**PCB 확인 필요: 프로브 기준점 표기와 Kelvin 배치 검사.**

SRC/DUT/Kelvin 및 PWR_RTN/GND_F 등의 probe point는 같은 전압으로 보이더라도 모두 같은 GND가 아니다. earth-grounded 오실로스코프 ground clip으로 두 기준점을 연결하면 절연/보호 경로를 우회한다.

TP 존재는 Kelvin routing을 보장하지 않는다. 실제 션트 pad에서 sense pair가 분기되고 load current가 sense trace를 흐르지 않도록 PCB 검사해야 한다.

근거: 현재 source contract / 제조사 IC application 대상 아님

회로 참조: [P12_DUT_TEST](../R2_CAPTURE_MCU_016/reference/after/P12_DUT_TEST.svg)

## B11 · STM32G0B1 MCU

**검토 필요: 신규 MCU pin application 대조 완료 범위와 펌웨어 미검증을 구분.**

U1100 STM32G0B1CBT6 GP LQFP48 기준: VBAT4, VREF5, VDD/VDDA6, VSS7, VSS30, VDDIO2 31 연결을 대조했다. F072용 pinout/firmware를 그대로 재사용하면 안 된다.

I²C1 PB6/7 AF6=INA 양전압; I²C2 PB10/11 AF6=MOSCATO; I²C3 PA7/6 AF9=VGL. 핀 배치 차원의 세 버스는 일관되나 실행 firmware 검증은 아니다.

PA14 SWCLK/BOOT0는 option-byte 정책이 필요하다. NRST는 유지하고 DDI RESET은 삭제되어 J1400.11 NC이다. UCPD dead-battery 기능이 재사용 GPIO에 영향을 주지 않도록 초기화 설정을 확인해야 한다.

근거: [STM32G0B1 / DS13560 Rev 6](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) — LQFP48 pinout / alternate functions; Fig.15; electrical characteristics · [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10

회로 참조: [P10_MCU](../R2_CAPTURE_MCU_016/reference/after/P10_MCU.svg)

## B12 · USB 절연 / ESD

**조건부 유지: 논리 application 일관됨. 커넥터 제조사 도면·USB layout/ESD 검토 필요.**

ADuM4160 USB측은5V VBUS/internal3.3V, MCU측 VBUS2/VDD2는CTRL_3V3로 regulator bypass 구성이다. USB_GND와 보드GND 분리, FS 설정과 attach 제어를 대조했다. 이 부품은 USB full-speed이며 high-speed480Mbps용이 아니다.

USB-C CC1/CC2 각각5.1k Rd, SBU NC, D+/D− 중복 접점 연결이다. TPD2EUSB30의 두 data/GND와 TPD1E10B06 보호 연결을 확인했다. 케이블 쪽에 가까운 ESD return·차동 routing은 PCB 검토가 필요하다.

근거: [ADuM4160 / Rev E](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf) — Pin functions; applications / power supply configurations · [TPD2EUSB30 / SLVSAC2G](https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf) — p.3 pin table; application/layout · [TPD1E10B06](https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf) — pin table; electrical/application

회로 참조: [P11_USB](../R2_CAPTURE_MCU_016/reference/after/P11_USB.svg)

## B13 · MOSCATO 제어 / 1.8V I²C

**조건부 유지: 1.8V 변환 구조 적절. 1MHz 케이블 동작과 전원 sequence는 확인 필요.**

U1300 SN74AXC2T45의 A=3.3V, B=1.8V, DIR=3.3V로 enable A→B 전송이다. 미사용 A2는GND, B2는NC로 부동 입력을 피한다.

U1310 TCA9406 A=SYS_1V8, B=CTRL_3V3, OE=SYS_1V8은 해당 rail 범위와 OE 기준에 맞는다. VCCA≤VCCB 조건을 따른다.

J1310 MCU / J1311 외부1.8V / J1312 MOSCATO 입력의 SDA/SCL은 별도 net이다. 점퍼는 target을 한 master에만 연결한다. 외부 모드에서 MCU와 동시에 연결하면 multi-master 보장이 생기는 것이 아니다.

근거: [SN74AXC2T45 / Rev.D](https://www.ti.com/lit/ds/symlink/sn74axc2t45.pdf) — pin functions, Ioff / VCC isolation, direction table · [TCA9406 / SCPS221G](https://www.ti.com/lit/ds/symlink/tca9406.pdf) — Pin functions; electrical characteristics; application · [TI I²C Bus Pullup Resistor Calculation](https://www.ti.com/lit/an/slva689a/slva689a.pdf) — p.3 식 5 및 상승시간 표

회로 참조: [P13_MOSCATO_I2C](../R2_CAPTURE_MCU_016/reference/after/P13_MOSCATO_I2C.svg)

## B14 · DUT 헤더 / 확장

**추가 정보 필요: harness와 DUT 전압·peak 조건 확정.**

J1400–J1404의 SRC와 DUT net 분리 및 삭제된 DDI RESET의 NC 상태를 기준으로 검토한다. 헤더의 GND, VGL 음전원, 보조 전원을 혼동하지 않도록 PCB와 harness 양쪽에 pin1·극성 표시가 필요하다.

근거: 현재 source contract / 제조사 IC application 대상 아님

회로 참조: [P12_DUT_TEST](../R2_CAPTURE_MCU_016/reference/after/P12_DUT_TEST.svg)

## B15 · LED / 기구 / 보조 TP

**조건부 유지: LED 정확한 MPN·기구/layout 검토 필요.**

표시 LED는 전원/상태 표시이며 precision power-good 판정의 대체가 아니다. 기구홀·로고·TP에는 IC application datasheet 합격이라는 표현을 적용하지 않는다.

근거: 현재 source contract / 제조사 IC application 대상 아님

회로 참조: [P12_DUT_TEST](../R2_CAPTURE_MCU_016/reference/after/P12_DUT_TEST.svg)

# 2. R·C 값 및 설계 목적 대조

## B1 · 12V 입력 보호

[P01_INPUT_AUX](../R2_CAPTURE_MCU_016/reference/after/P01_INPUT_AUX.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| R103 · ILIM | IOL[A] = 12 / R[kΩ] → 12 / 8.06 = 1.4888 A. 1.50 A를 목표로 역산하면 12 / 1.50 = 8.00 kΩ. | 8.06 kΩ은 1.50 A보다 약 0.74% 낮게 설정한다. 12 V × 1.489 A ≈ 17.87 W는 입력 환산값이다. MOSCATO 최대 부하와 동시 기동전류가 없어 1.5 A 선정의 적합성은 미확정이다. | TPS26600 §9.3.5.1.1 식 3, §10.2.2.2 식 9 |
| R103 · 공차 | 저항 ±1%만 적용하면 1.474~1.504 A. IC 편차를 ±5%로 가정하면 1.400~1.579 A. | 8 kΩ, VIN−VOUT = 1 V에서 TI 규격은 1.425~1.575 A다. 8.06 kΩ에 비례 적용한 추정 범위다. 과부하에서는 전류를 제한하고 열 차단 후 재시도할 수 있다. | TPS26600 §7.5 IOL, MODE = RTN |
| UVLO · 상승 문턱 | VIN = Vth × (1 + R상/R하) = 1.19 × (1 + 110/14.99) = 9.922 V. 공차 조합 9.780~10.232 V. | R100~102의 탭별 하단 저항은 14.99 kΩ이다. Vth 1.175~1.225 V와 저항 ±0.1%를 조합했다. 핀 누설·히스테리시스·과도 지연은 제외했다. | TPS26600 §7.5, §10.2.2.3 |
| OVP · 상승 문턱 | VIN = Vth × (1 + R상/R하) = 1.19 × (1 + 114.99/10) = 14.874 V. 공차 조합 14.597~15.339 V. | R100~102의 탭별 하단 저항은 10 kΩ이다. Vth 1.17~1.225 V와 저항 ±0.1%를 조합했다. 핀 누설·히스테리시스·과도 지연은 제외했다. | TPS26600 §7.5, §10.2.2.3 |
| C101 · 상승 시간 | t = ΔV × C / (G × I) = 12 V × 100 nF / (24.6 × 4.7 µA) = 10.38 ms. C ±10%, G 23.75~25.5, I 4~5.5 µA 조합은 7.70~13.89 ms. | 보호 출력의 상승을 늦추면 용량성 돌입전류가 감소한다. 전류 제한이나 실제 부하에 따라 시간이 더 길어질 수 있다. | TPS26600 §7.5, §10.2.2.5 |
| C102·103, B02·03 입력 | C합 = 47 + 0.1 + 2 × (10 + 10 + 0.1) = 87.3 µF. I = C × ΔV/t ≈ 101 mA. | 보호 출력에 직접 연결된 명목 용량만 합산했다. RAW 측 C100·104와 buck 출력은 제외했다. 동작을 시작한 변환기의 입력전류는 따로 더해야 한다. | VIN_12V_PROT 연결표 · 전하 보존 |
| R104 · FLT | LOW일 때 I ≈ 3.3 V / 10 kΩ = 0.33 mA. P ≈ 1.09 mW. | 3.3 V 로직 레벨을 형성한다. CTRL 전원이 꺼지면 HIGH 판독을 보장할 수 없다. | TPS26600 §9.3.5.3 · 옴의 법칙 |
| D100 · 보호 협조 | 17 V − 15.339 V ≈ 1.66 V. 상승률이 1 V/µs인 가정에서는 약 1.66 µs에 이 여유가 소진된다. | OVP 상단과 buck 권장 입력 상한을 비교한 예시다. 입력 서지와 출력 파형은 다를 수 있다. TVS의 18 V 표기만으로 보호를 확정할 수 없다. | TPS26600 §11.1 · TPS62130A 권장 동작 조건 |
| VBAT 1 A · 12 V 입력 환산 | 3.8 V × 1 A / (12 V × 0.90) ≈ 352 mA. AUX 5 V에 0.5 A 가정 시 합계 약 583 mA. | 두 변환기 효율 90% 예시다. R103 8.06 kΩ 유지. 동시 기동·최저 입력·전체 부하 조건은 별도 확인한다. | 전력 보존 · 사용자 VBAT 최대 1 A |

**설계 해석**

R100 110k / R101 4.99k / R102 10k: 1.19V 기준 UVLO≈9.922V, OVP≈14.874V. 정확한 동작 범위에는 기준전압·저항 공차가 추가된다. R103 8.06k는 약 1.489A 제한을 설정한다.

C101 100nF: 4.7µA와 gain 24.6의 대표값에서 12V 상승 약 10.38ms. C102 47µF만 충전해도 약 54.3mA이며 실제 돌입전류는 downstream 입력 커패시터·부하까지 더해야 한다.

D100 SMBJ18CA의 기록된 29.2V clamp는 downstream TPS62130A의 17V 동작 상한을 직접 보장하지 않는다. OVP 차단 지연·surge 파형·TVS 공차를 포함한 협조가 미확정이다. 18V 표시는 18V로 clamp한다는 뜻이 아니다.

자료 · [TPS2660 / SLVSDG2G](https://www.ti.com/lit/ds/symlink/tps2660.pdf) — §6, §7.5, §9.3, application/layout · [Same Sky PJ-102AH](https://www.sameskydevices.com/product/resource/pj-102ah.pdf) — mechanical/pin drawing

[TPS2660 / SLVSDG2G 원문](../R2_DATASHEET_REVIEW_008/sources/tps2660.pdf) · [Same Sky PJ-102AH 원문](../R2_DATASHEET_REVIEW_008/sources/pj102.pdf)

## B2 · AUX 5V buck

[P01_INPUT_AUX](../R2_CAPTURE_MCU_016/reference/after/P01_INPUT_AUX.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| AUX · R200+R201 / R202 | Vout = 0.8 × (1 + 525/100) = 5.000000 V. I분압 = 0.8 V / 100 kΩ = 8.000 µA. | TI 권장 최소 2 µA의 4배다. 저항 ±0.1%만 반영한 상향 편차는 0.8 × (525/100) × (1.001/0.999 − 1) = 8.408 mV. | TPS62130A §9.2.2.1 |
| C205 · SS/TR | tSS = CSS × 1.25 V / ISS = 3.3 nF × 1.25 V / 2.5 µA = 1.650 ms. 3.3 nF × (0.95~1.05)와 2.7~2.3 µA 조합은 1.451~1.883 ms. | 출력 44 µF만 충전하는 선형 램프의 평균은 C × V/t = 133.3 mA다. EN 지연과 부하, 후단 커패시터는 별도다. | TPS62130A p.16 식 10 및 전기적 특성 ISS/TR |
| L200 · 연속 전도 | ΔIL = Vo × (1−Vo/Vin)/(L × f) = 5 × (1−5/12)/(2.2 µH × 2.5 MHz) = 0.530 A p-p. 3 A 예시에서 Ipk = 3 + ΔIL/2 = 3.265 A. | L이 −20%이면 같은 조건에서 Ipk ≈ 3.331 A다. 실제 최대 부하에서 포화전류 및 RMS 정격과 비교한다. 경부하 절전 모드에는 이 근사를 적용하지 않는다. | TPS62130A §8.3.5, §9.2.2.2.1 |
| C203·204 · 출력 리플 | ΔVC ≈ ΔIL/(8 f C) = 0.530/(8 × 2.5 MHz × 44 µF) ≈ 0.603 mV p-p. | 유효 용량이 절반이면 용량성 리플이 두 배로 커진다. ESR 기여분은 ΔIL × ESR으로 별도 계산한다. 입력 10 µF 두 개는 PVIN 전류 루프, 100 nF는 AVIN 근접 배치가 중요하다. | 삼각파 적분 · TPS62130A 표 9-2, §9.2.2.2.2 |
| R203 · PG | 상승 대표값 0.95 × 5 = 4.750 V, 하강 0.90 × 5 = 4.500 V. LOW 부하 ≤ 3.3 V / 10 kΩ = 0.33 mA. | 상승 92~98%, 하강 87~94% 범위다. PG는 히스테리시스를 갖는다. CTRL_3V3가 올라온 이후 판독한다. | TPS62130A VTH_PG, §8.3.3 표 8-2 |

**설계 해석**

R200 523k + R201 2k / R202 100k: 0.8×(1+525/100)=5.000V. AUX_5V_FB_MID는 525k를 표준값 두 개로 만든 중간 접속일 뿐 별도 제어 신호가 아니다.

C205 3.3nF의 대표 soft-start는 약 1.650 ms. 12V·2.5MHz·2.2µH에서 인덕터 리플 약 0.530A p-p. 3A 부하를 가정하면 peak 약 3.265A이며 이는 실제 부하 확정값이 아니다.

44µF 명목 출력은 데이터시트의 22–47µF 예시 영역에 가깝지만 실제 MPN의 유효 용량·ESR 및 인덕터 포화전류를 확인해야 한다. XFL4020-222MEC의 정격을 이 보고서에서 새로 확정하지 않았다.

자료 · [TPS6213x / SLVSAG7F](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) — §9.2.2, Table 9-2, layout

[TPS6213x / SLVSAG7F 원문](../R2_DATASHEET_REVIEW_008/sources/tps62130a.pdf)

## B3 · VBAT 3.8V buck

[P02_VBAT_CTRL](../R2_CAPTURE_MCU_016/reference/after/P02_VBAT_CTRL.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| VBAT · R300+R301 / R302 | Vout = 0.8 × (1 + 375/100) = 3.800000 V. I분압 = 0.8 V / 100 kΩ = 8.000 µA. | TI 권장 최소 2 µA의 4배다. 저항 ±0.1%만 반영한 상향 편차는 0.8 × (375/100) × (1.001/0.999 − 1) = 6.006 mV. | TPS62130A §9.2.2.1 |
| C305 · SS/TR | tSS = CSS × 1.25 V / ISS = 3.3 nF × 1.25 V / 2.5 µA = 1.650 ms. 3.3 nF × (0.95~1.05)와 2.7~2.3 µA 조합은 1.451~1.883 ms. | 출력 44 µF만 충전하는 선형 램프의 평균은 C × V/t = 101.3 mA다. EN 지연과 부하, 후단 커패시터는 별도다. | TPS62130A p.16 식 10 및 전기적 특성 ISS/TR |
| L300 · 연속 전도 | ΔIL = Vo × (1−Vo/Vin)/(L × f) = 3.8 × (1−3.8/12)/(2.2 µH × 2.5 MHz) = 0.472 A p-p. 3 A 예시에서 Ipk = 3 + ΔIL/2 = 3.236 A. | L이 −20%이면 같은 조건에서 Ipk ≈ 3.295 A다. 실제 최대 부하에서 포화전류 및 RMS 정격과 비교한다. 경부하 절전 모드에는 이 근사를 적용하지 않는다. | TPS62130A §8.3.5, §9.2.2.2.1 |
| C303·304 · 출력 리플 | ΔVC ≈ ΔIL/(8 f C) = 0.472/(8 × 2.5 MHz × 44 µF) ≈ 0.537 mV p-p. | 유효 용량이 절반이면 용량성 리플이 두 배로 커진다. ESR 기여분은 ΔIL × ESR으로 별도 계산한다. 입력 10 µF 두 개는 PVIN 전류 루프, 100 nF는 AVIN 근접 배치가 중요하다. | 삼각파 적분 · TPS62130A 표 9-2, §9.2.2.2.2 |
| R303 · PG | 상승 대표값 0.95 × 3.8 = 3.610 V, 하강 0.90 × 3.8 = 3.420 V. LOW 부하 ≤ 3.3 V / 10 kΩ = 0.33 mA. | 상승 92~98%, 하강 87~94% 범위다. PG는 히스테리시스를 갖는다. CTRL_3V3가 올라온 이후 판독한다. | TPS62130A VTH_PG, §8.3.3 표 8-2 |
| R304 · EN | 외부 100 kΩ과 내부 약 400 kΩ의 병렬은 80 kΩ이다. HIGH에서 3.3 V / 80 kΩ ≈ 41 µA. | MCU 초기화 중 기본 OFF를 유지한다. 내부 풀다운은 대표값이다. | TPS62130A §8.3.1 |
| R305 · 잔류 전압 | I = 3.8/1k = 3.8 mA. P = 3.8²/1k = 14.44 mW. t10% = −RC ln(0.1) = 1 kΩ × 44 µF × 2.303 ≈ 101 ms. | 저항을 두 배로 늘리면 상시 손실은 절반, 방전 시간은 두 배가 된다. 다른 전원에서 역급전되면 이 방전식을 쓸 수 없다. | RC 자연 방전 · 실제 VBAT 연결 |
| C303·304 · 0→1 A | ΔV = ∫(I부하 − IL)dt / Ceff. 부족 전하 2 µC 가정 시 44 / 33 / 22 µF에서 각각 45 / 61 / 91 mV 하강한다. | 2 µC는 부족 전류 1 A가 2 µs 지속된 예시다. 현재 22 µF 두 개 유지. DC bias, ESR·ESL, U900 입력 캡과 부하 상승시간에 따라 달라진다. | TPS62130A 표 9-2, 그림 9-32 · 실제 시험 조건과 다름 |

**설계 해석**

R300 374k + R301 1k / R302 100k → 3.800V. R305 1k는 정상 시 3.8mA / 14.44mW를 계속 소비한다.

C303/C304 44µF만 고려하면 R305와 τ=44ms, 10%까지 약 101ms. 실제 방전은 PMIC 부하·커패시터 유효값에 따라 달라진다.

C305 3.3nF → 대표 soft-start 1.650 ms. 인덕터 리플 약 0.472A p-p; 3A 가정 peak 3.236A. VBAT 1 A에서 명목 피크는 약 1.236 A다. 실제 온도와 포화 여유는 부품 곡선으로 확인한다.

자료 · [TPS6213x / SLVSAG7F](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) — §9.2.2, Table 9-2, layout

[TPS6213x / SLVSAG7F 원문](../R2_DATASHEET_REVIEW_008/sources/tps62130a.pdf)

## B4 · CTRL 3.3V

[P02_VBAT_CTRL](../R2_CAPTURE_MCU_016/reference/after/P02_VBAT_CTRL.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| CTRL · R400+R401 / R402 | Vout = 0.8 × (1 + 31.25/10) = 3.300000 V. I분압 = 0.8 V / 10 kΩ = 80.000 µA. | 10 kΩ은 TI의 저잡음 권고 5 µA 이상을 명목상 충족한다. 누설 감도는 아래와 같다. 저항 ±0.1%만 반영한 상향 편차는 0.8 × (31.25/10) × (1.001/0.999 − 1) = 5.005 mV. | TPS7A90 §7.1.1 식 3 |
| CTRL · FB와 발열 | ΔVFB ≈ IFB × R상 = 100 nA × 31.25 kΩ → ±3.125 mV. P ≈ (Vin−Vo) × Iout → 100 mA 예시 170.0 mW. | 누설 시험 조건은 VIN 6.5 V, VFB 0.8 V다. 실제 오차는 입력·온도에 따라 달라진다. 열 검토는 IQ 손실을 더해 TJ ≈ TA + P × θJA로 한다. | TPS7A90 §5.5 IFB, §6.3.3, §7.1.4 |
| C405 · CTRL 기동 | tSS = Vref × C / I = 0.8 V × 100 nF / 6.2 µA ≈ 12.90 ms. I충전 ≈ 44 µF × 3.3 V / 12.90 ms = 11.26 mA. | SS_CTRL = GND 기준이다. C ±10%와 4~9 µA를 조합하면 8~22 ms다. SRC의 22 µF 두 개만 고려했다. C406 100 pF는 미실장이라 계산에서 제외했다. | TPS7A90 §7.1.2.2 식 6, §7.1.3 |
| R404 · PG | IPG ≤ 3.3 V / 10 kΩ = 0.33 mA. EN은 AUX 5 V에 직접 연결된다. | PG 10 kΩ은 권고 10~100 kΩ의 하단이다. 낮은 저항은 상승을 빠르게 하고 LOW 소비를 늘린다. | TPS7A90 §5.3, §6.3.7 |
| 입출력 MLCC | 50% 잔존 가정 시 입력 44 → 22 µF, 출력 44 → 22 µF. ΔV ≈ I × Δt/C이므로 10 mA를 10 µs 동안 22 µF가 공급하면 4.55 mV 하강한다. | 이 예시는 레귤레이터 응답과 ESR을 제외한다. TI의 10 µF 명목 권고에는 이미 50% 감액 가정이 있다. 실제 MPN의 전압·온도 곡선을 적용한다. | TPS7A90 §7.1.3.1 · 전하 보존 |

**설계 해석**

R400 30.9 kΩ + R401 350 Ω, R402 10 kΩ → 3.300 V. IFB ±100 nA를 적용한 민감도는 ±3.125 mV다. 6개 LDO의 분압 전류는 각 80 µA로 총 480 µA다. 기존 대비 448 µA 증가한다.

C400/C401 입력 22µF×2, 출력 22µF×2와 bypass. DC bias·온도 후 유효 용량을 확인해야 한다. NR/SS 대표 기동 12.9ms, C±10% 및 4–9µA 범위 조합 시 약 8–22ms이다.

손실은 (5−3.3)×Iout + IQ 항이다. 100mA면 약 170mW, 300mA면 510mW, 500mA면 850mW. MCU·10개 INA·하위 LDO 부하를 합산하고 PCB 열저항으로 접합온도를 계산해야 한다.

자료 · [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3

[TPS7A90 / SBVS324B 원문](../R2_DATASHEET_REVIEW_008/sources/tps7a90.pdf)

## B5 · DIG / VDDI / VCI

[P03_DIG](../R2_CAPTURE_MCU_016/reference/after/P03_DIG.svg) · [P04_VDDI_GROUP](../R2_CAPTURE_MCU_016/reference/after/P04_VDDI_GROUP.svg) · [P05_VCI](../R2_CAPTURE_MCU_016/reference/after/P05_VCI.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| DIG · R500 / R502 | Vout = 0.8 × (1 + 5.6/10) = 1.248000 V. I분압 = 0.8 V / 10 kΩ = 80.000 µA. | 10 kΩ은 TI의 저잡음 권고 5 µA 이상을 명목상 충족한다. 누설 감도는 아래와 같다. 저항 ±0.1%만 반영한 상향 편차는 0.8 × (5.6/10) × (1.001/0.999 − 1) = 0.897 mV. | TPS7A90 §7.1.1 식 3 |
| DIG · FB와 발열 | ΔVFB ≈ IFB × R상 = 100 nA × 5.6 kΩ → ±0.560 mV. P ≈ (Vin−Vo) × Iout → 100 mA 예시 205.2 mW. | 누설 시험 조건은 VIN 6.5 V, VFB 0.8 V다. 실제 오차는 입력·온도에 따라 달라진다. 열 검토는 IQ 손실을 더해 TJ ≈ TA + P × θJA로 한다. | TPS7A90 §5.5 IFB, §6.3.3, §7.1.4 |
| C505 · DIG 기동 | tSS = Vref × C / I = 0.8 V × 100 nF / 6.2 µA ≈ 12.90 ms. I충전 ≈ 44 µF × 1.248 V / 12.90 ms = 4.26 mA. | SS_CTRL = GND 기준이다. C ±10%와 4~9 µA를 조합하면 8~22 ms다. SRC의 22 µF 두 개만 고려했다. C506 100 pF는 미실장이라 계산에서 제외했다. | TPS7A90 §7.1.2.2 식 6, §7.1.3 |
| VDDI · R520+R521 / R522 | Vout = 0.8 × (1 + 12.626/10) = 1.810080 V. I분압 = 0.8 V / 10 kΩ = 80.000 µA. | 10 kΩ은 TI의 저잡음 권고 5 µA 이상을 명목상 충족한다. 누설 감도는 아래와 같다. 저항 ±0.1%만 반영한 상향 편차는 0.8 × (12.626/10) × (1.001/0.999 − 1) = 2.022 mV. | TPS7A90 §7.1.1 식 3 |
| VDDI · FB와 발열 | ΔVFB ≈ IFB × R상 = 100 nA × 12.626 kΩ → ±1.263 mV. P ≈ (Vin−Vo) × Iout → 100 mA 예시 149.0 mW. | 누설 시험 조건은 VIN 6.5 V, VFB 0.8 V다. 실제 오차는 입력·온도에 따라 달라진다. 열 검토는 IQ 손실을 더해 TJ ≈ TA + P × θJA로 한다. | TPS7A90 §5.5 IFB, §6.3.3, §7.1.4 |
| C525 · VDDI 기동 | tSS = Vref × C / I = 0.8 V × 100 nF / 6.2 µA ≈ 12.90 ms. I충전 ≈ 44 µF × 1.81008 V / 12.90 ms = 6.17 mA. | SS_CTRL = GND 기준이다. C ±10%와 4~9 µA를 조합하면 8~22 ms다. SRC의 22 µF 두 개만 고려했다. C526 100 pF는 미실장이라 계산에서 제외했다. | TPS7A90 §7.1.2.2 식 6, §7.1.3 |
| VCI · R540+R541 / R542 | Vout = 0.8 × (1 + 27.687/10) = 3.014960 V. I분압 = 0.8 V / 10 kΩ = 80.000 µA. | 10 kΩ은 TI의 저잡음 권고 5 µA 이상을 명목상 충족한다. 누설 감도는 아래와 같다. 저항 ±0.1%만 반영한 상향 편차는 0.8 × (27.687/10) × (1.001/0.999 − 1) = 4.434 mV. | TPS7A90 §7.1.1 식 3 |
| VCI · FB와 발열 | ΔVFB ≈ IFB × R상 = 100 nA × 27.687 kΩ → ±2.769 mV. P ≈ (Vin−Vo) × Iout → 100 mA 예시 28.5 mW. | 누설 시험 조건은 VIN 6.5 V, VFB 0.8 V다. 실제 오차는 입력·온도에 따라 달라진다. 열 검토는 IQ 손실을 더해 TJ ≈ TA + P × θJA로 한다. | TPS7A90 §5.5 IFB, §6.3.3, §7.1.4 |
| C545 · VCI 기동 | tSS = Vref × C / I = 0.8 V × 100 nF / 6.2 µA ≈ 12.90 ms. I충전 ≈ 44 µF × 3.01496 V / 12.90 ms = 10.28 mA. | SS_CTRL = GND 기준이다. C ±10%와 4~9 µA를 조합하면 8~22 ms다. SRC의 22 µF 두 개만 고려했다. C546 100 pF는 미실장이라 계산에서 제외했다. | TPS7A90 §7.1.2.2 식 6, §7.1.3 |
| R504·524·544 · PG | IPG ≤ 3.3 V / 10 kΩ = 0.33 mA. EN의 각 100 kΩ은 3.3 V에서 33 µA를 소모한다. | PG 10 kΩ은 권고 10~100 kΩ의 하단이다. 낮은 저항은 상승을 빠르게 하고 LOW 소비를 늘린다. | TPS7A90 §5.3, §6.3.7 |
| 입출력 MLCC | 50% 잔존 가정 시 입력 10 → 5 µF, 출력 44 → 22 µF. ΔV ≈ I × Δt/C이므로 10 mA를 10 µs 동안 22 µF가 공급하면 4.55 mV 하강한다. | 이 예시는 레귤레이터 응답과 ESR을 제외한다. TI의 10 µF 명목 권고에는 이미 50% 감액 가정이 있다. 실제 MPN의 전압·온도 곡선을 적용한다. | TPS7A90 §7.1.3.1 · 전하 보존 |
| SRC 선택과 DUT 전압 | VDUT = VSRC − I × Rsh. DIG는 1.248 − 0.003 × 5 = 1.233 V. VDDI는 1.81008 − 0.0005 × 20 = 1.80008 V. VCI는 3.01496 − 0.00015 × 100 = 2.99996 V. | R506·526·546만 실장한다. 두 선택 저항을 모두 실장하면 션트를 우회하고 모두 빼면 FB 경로가 열린다. 배선과 출력 오차는 별도다. | B5 연결표 · 승인된 SRC 피드백 |
| 공통 VDDI | 공통 전류 ≈ 500 + 200 + 300 = 1,000 µA. 각 DUT 전압은 1.81008 − I분기 × 20 Ω → 1.80008 / 1.80608 / 1.80408 V. | 공통 배선은 합계, R527·787·797은 각 분기 전류만 받는다. LPDP 슬립 50 µA에서는 1 mV 하강한다. | 사용자 평균 전류 · 키르히호프 전류 법칙 |
| 2.2 µF · 부하 전환 | τ = Rsh × CDUT → 5 × 2.2 = 11 µs, 100 × 2.2 = 220 µs. 이상적 계단에서 변화량의 99%까지 4.605τ ≈ 51 µs / 1.01 ms. | DIG 5 Ω은 10 Ω 대비 강하와 감지 전압을 모두 절반으로 줄인다. 점퍼·출력 임피던스를 제외한 1차 근사다. | DUT 커패시터 사용자 제공 · RC 응답 |

**설계 해석**

DIG 5.60 kΩ / 10 kΩ → 1.248 V. 슬립 약 0 mA에서 1.248 V, 1.5 mA에서 1.2405 V, 3 mA에서 1.233 V다. 1.24 V 목표 대비 +8~−7 mV로 계산된다. 배선과 LDO 오차는 제외했다.

VDDI (12.4 kΩ + 226 Ω) / 10 kΩ → 1.81008 V. 분기별 DUT 전압은 VDDI 500 µA에서 1.80008 V, LPDP 200 µA에서 1.80608 V, OSC 300 µA에서 1.80408 V다. LPDP 슬립 50 µA에서는 1.80908 V다.

VCI (27.4 kΩ + 287 Ω) / 10 kΩ → 3.01496 V. 150 µA × 100 Ω = 15 mV 하강하여 DUT는 약 2.99996 V다. 3.3 V와의 명목 차이는 285 mV이며 저부하에서의 실제 출력 오차를 확인한다.

±100 nA 시험 조건에서 FB 민감도는 DIG ±0.560 mV, VDDI ±1.263 mV, VCI ±2.769 mV다. TPS7A90 ±1% 출력 사양은 5 mA 이상 조건이다. 분압 전류 80 µA를 포함해도 저부하 영역은 별도 검증해야 한다.

엄격한 ±10mV 전환 순간 조건은 철회된 기준으로 취급했다. 원래 조건을 다시 요구하면 현 DIG 5Ω SRC 구성의 합격을 주장할 수 없다.

자료 · [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3 · [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10

[TPS7A90 / SBVS324B 원문](../R2_DATASHEET_REVIEW_008/sources/tps7a90.pdf) · [INA228 / SLYS021A 원문](../R2_DATASHEET_REVIEW_008/sources/ina228.pdf)

## B6 · IO 1.2V / SYS 1.8V

[P06_IO_SYS](../R2_CAPTURE_MCU_016/reference/after/P06_IO_SYS.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| IO · R600 / R602 | Vout = 0.8 × (1 + 5/10) = 1.200000 V. I분압 = 0.8 V / 10 kΩ = 80.000 µA. | 10 kΩ은 TI의 저잡음 권고 5 µA 이상을 명목상 충족한다. 누설 감도는 아래와 같다. 저항 ±0.1%만 반영한 상향 편차는 0.8 × (5/10) × (1.001/0.999 − 1) = 0.801 mV. | TPS7A90 §7.1.1 식 3 |
| IO · FB와 발열 | ΔVFB ≈ IFB × R상 = 100 nA × 5 kΩ → ±0.500 mV. P ≈ (Vin−Vo) × Iout → 100 mA 예시 210.0 mW. | 누설 시험 조건은 VIN 6.5 V, VFB 0.8 V다. 실제 오차는 입력·온도에 따라 달라진다. 열 검토는 IQ 손실을 더해 TJ ≈ TA + P × θJA로 한다. | TPS7A90 §5.5 IFB, §6.3.3, §7.1.4 |
| C605 · IO 기동 | tSS = Vref × C / I = 0.8 V × 100 nF / 6.2 µA ≈ 12.90 ms. I충전 ≈ 44 µF × 1.2 V / 12.90 ms = 4.09 mA. | SS_CTRL = GND 기준이다. C ±10%와 4~9 µA를 조합하면 8~22 ms다. SRC의 22 µF 두 개만 고려했다. C606 100 pF는 미실장이라 계산에서 제외했다. | TPS7A90 §7.1.2.2 식 6, §7.1.3 |
| SYS · R620+R621 / R622 | Vout = 0.8 × (1 + 12.5/10) = 1.800000 V. I분압 = 0.8 V / 10 kΩ = 80.000 µA. | 10 kΩ은 TI의 저잡음 권고 5 µA 이상을 명목상 충족한다. 누설 감도는 아래와 같다. 저항 ±0.1%만 반영한 상향 편차는 0.8 × (12.5/10) × (1.001/0.999 − 1) = 2.002 mV. | TPS7A90 §7.1.1 식 3 |
| SYS · FB와 발열 | ΔVFB ≈ IFB × R상 = 100 nA × 12.5 kΩ → ±1.250 mV. P ≈ (Vin−Vo) × Iout → 100 mA 예시 150.0 mW. | 누설 시험 조건은 VIN 6.5 V, VFB 0.8 V다. 실제 오차는 입력·온도에 따라 달라진다. 열 검토는 IQ 손실을 더해 TJ ≈ TA + P × θJA로 한다. | TPS7A90 §5.5 IFB, §6.3.3, §7.1.4 |
| C625 · SYS 기동 | tSS = Vref × C / I = 0.8 V × 100 nF / 6.2 µA ≈ 12.90 ms. I충전 ≈ 44 µF × 1.8 V / 12.90 ms = 6.14 mA. | SS_CTRL = GND 기준이다. C ±10%와 4~9 µA를 조합하면 8~22 ms다. SRC의 22 µF 두 개만 고려했다. C626 100 pF는 미실장이라 계산에서 제외했다. | TPS7A90 §7.1.2.2 식 6, §7.1.3 |
| R604·624 · PG | IPG ≤ 3.3 V / 10 kΩ = 0.33 mA. EN의 각 100 kΩ은 3.3 V에서 33 µA를 소모한다. | PG 10 kΩ은 권고 10~100 kΩ의 하단이다. 낮은 저항은 상승을 빠르게 하고 LOW 소비를 늘린다. | TPS7A90 §5.3, §6.3.7 |
| 입출력 MLCC | 50% 잔존 가정 시 입력 10 → 5 µF, 출력 44 → 22 µF. ΔV ≈ I × Δt/C이므로 10 mA를 10 µs 동안 22 µF가 공급하면 4.55 mV 하강한다. | 이 예시는 레귤레이터 응답과 ESR을 제외한다. TI의 10 µF 명목 권고에는 이미 50% 감액 가정이 있다. 실제 MPN의 전압·온도 곡선을 적용한다. | TPS7A90 §7.1.3.1 · 전하 보존 |
| 동시 부하 예시 | IO와 SYS가 각각 100 mA이면 CTRL에서 약 200 mA를 요구한다. U400의 추가 손실 ≈ 1.7 V × 0.2 A = 340 mW. | 두 LDO 자체의 손실 210 + 150 mW까지 합치면 이 경로에서만 약 700 mW다. MCU·INA와 각 IQ는 별도다. | TPS7A90 §7.1.4 · 가정 부하 |

**설계 해석**

IO 5 kΩ / 10 kΩ → 1.200 V, SYS (12.4 kΩ + 100 Ω) / 10 kΩ → 1.800 V. FB 민감도는 각각 ±0.50 mV, ±1.25 mV다.

입력 10µF+100nF, 출력 22µF×2, NR/SS 100nF, feedforward 100pF DNP. 데이터시트 10µF 명목 권고는 50% derating 가정을 포함하므로 10µF 표기만 보고 미달이라고 하지 않는다. 실제 effective C는 별도 확인한다.

3.3V 입력에서 100mA 예시 손실 IO 약210mW / SYS 약150mW. 500mA 부품 정격이 실제 PCB에서 두 레일 동시 최대 부하를 보장하지 않는다.

자료 · [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3

[TPS7A90 / SBVS324B 원문](../R2_DATASHEET_REVIEW_008/sources/tps7a90.pdf)

## B7 · 양전압 10채널 측정

[P03_DIG](../R2_CAPTURE_MCU_016/reference/after/P03_DIG.svg) · [P04_VDDI_GROUP](../R2_CAPTURE_MCU_016/reference/after/P04_VDDI_GROUP.svg) · [P05_VCI](../R2_CAPTURE_MCU_016/reference/after/P05_VCI.svg) · [P07_ANALOG](../R2_CAPTURE_MCU_016/reference/after/P07_ANALOG.svg) · [P08_VGH](../R2_CAPTURE_MCU_016/reference/after/P08_VGH.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| VDDI_DIG · R507 | 평균 조건 3000 µA × 5 Ω = 15 mV. P = I²R = 45 µW. IFS = 163.84 mV / 5 Ω = 32.7680 mA. | 1 µV / 5 Ω = 0.2 µA, 이 전류의 0.00667%에 해당한다. 범위가 있으면 평균 상단을 적용했다. 파형이 있으면 발열은 Irms²R로 평가한다. | U700 · INA228 §7.6, §8.2.2.1 · ADCRANGE 0 |
| VDDI · R527 | 평균 조건 500 µA × 20 Ω = 10 mV. P = I²R = 5 µW. IFS = 163.84 mV / 20 Ω = 8.1920 mA. | 1 µV / 20 Ω = 0.05 µA, 이 전류의 0.01%에 해당한다. 범위가 있으면 평균 상단을 적용했다. 파형이 있으면 발열은 Irms²R로 평가한다. | U710 · INA228 §7.6, §8.2.2.1 · ADCRANGE 0 |
| VCI · R547 | 평균 조건 150 µA × 100 Ω = 15 mV. P = I²R = 2.25 µW. IFS = 163.84 mV / 100 Ω = 1.6384 mA. | 1 µV / 100 Ω = 0.01 µA, 이 전류의 0.00667%에 해당한다. 범위가 있으면 평균 상단을 적용했다. 파형이 있으면 발열은 Irms²R로 평가한다. | U720 · INA228 §7.6, §8.2.2.1 · ADCRANGE 0 |
| AVDDH1 · R737 | 평균 조건 400 µA × 3.01 Ω = 1.204 mV. P = I²R = 0.4816 µW. IFS = 163.84 mV / 3.01 Ω = 54.4319 mA. | 1 µV / 3.01 Ω = 0.3322 µA, 이 전류의 0.0831%에 해당한다. 범위가 있으면 평균 상단을 적용했다. 파형이 있으면 발열은 Irms²R로 평가한다. | U730 · INA228 §7.6, §8.2.2.1 · ADCRANGE 0 |
| AVDDH2_S_O · R747 | 평균 조건 7000 µA × 3.01 Ω = 21.07 mV. P = I²R = 147.49 µW. IFS = 163.84 mV / 3.01 Ω = 54.4319 mA. | 1 µV / 3.01 Ω = 0.3322 µA, 이 전류의 0.00475%에 해당한다. 범위가 있으면 평균 상단을 적용했다. 파형이 있으면 발열은 Irms²R로 평가한다. | U740 · INA228 §7.6, §8.2.2.1 · ADCRANGE 0 |
| VGH1 · R757 | 예시 30 µA × 3.01 Ω = 0.0903 mV. P = I²R = 0.002709 µW. IFS = 163.84 mV / 3.01 Ω = 54.4319 mA. | 1 µV / 3.01 Ω = 0.3322 µA, 이 전류의 1.11%에 해당한다. 30 µA는 수십 µA의 예시다. 파형이 있으면 발열은 Irms²R로 평가한다. | U750 · INA228 §7.6, §8.2.2.1 · ADCRANGE 0 |
| AVDDH2_GM · R767 | 평균 조건 400 µA × 3.01 Ω = 1.204 mV. P = I²R = 0.4816 µW. IFS = 163.84 mV / 3.01 Ω = 54.4319 mA. | 1 µV / 3.01 Ω = 0.3322 µA, 이 전류의 0.0831%에 해당한다. 범위가 있으면 평균 상단을 적용했다. 파형이 있으면 발열은 Irms²R로 평가한다. | U760 · INA228 §7.6, §8.2.2.1 · ADCRANGE 0 |
| VGH2 · R777 | 예시 30 µA × 3.01 Ω = 0.0903 mV. P = I²R = 0.002709 µW. IFS = 163.84 mV / 3.01 Ω = 54.4319 mA. | 1 µV / 3.01 Ω = 0.3322 µA, 이 전류의 1.11%에 해당한다. 30 µA는 수십 µA의 예시다. 파형이 있으면 발열은 Irms²R로 평가한다. | U770 · INA228 §7.6, §8.2.2.1 · ADCRANGE 0 |
| VDDI_LPDP · R787 | 평균 조건 200 µA × 20 Ω = 4 mV. P = I²R = 0.8 µW. IFS = 163.84 mV / 20 Ω = 8.1920 mA. | 1 µV / 20 Ω = 0.05 µA, 이 전류의 0.025%에 해당한다. 범위가 있으면 평균 상단을 적용했다. 파형이 있으면 발열은 Irms²R로 평가한다. | U780 · INA228 §7.6, §8.2.2.1 · ADCRANGE 0 |
| VDDI_OSC · R797 | 평균 조건 300 µA × 20 Ω = 6 mV. P = I²R = 1.8 µW. IFS = 163.84 mV / 20 Ω = 8.1920 mA. | 1 µV / 20 Ω = 0.05 µA, 이 전류의 0.0167%에 해당한다. 범위가 있으면 평균 상단을 적용했다. 파형이 있으면 발열은 Irms²R로 평가한다. | U790 · INA228 §7.6, §8.2.2.1 · ADCRANGE 0 |
| R507 · 환산과 적산 | LSB = 312.5 nV / 5 Ω = 62.5 nA. CAL = 13107.2 × 10⁶ × 62.5 nA × 5 Ω = 4096. ΔQ = Δcount × CURRENT_LSB. 1초에 24,000 count 증가 예시는 1.5 mC / 1 s = 1.5 mA. | CHARGE는 부호 있는 40비트다. 전원 안정화 후 동일한 위상에서 읽고 실제 시간으로 나눈다. 120 Hz에서 1초는 120주기, 1 Hz에서는 1주기다. | INA228 §8.1.2 식 7, §7.6.1.11 |
| R702 · ALERT | Vtrip = 100 × 5 µV = 0.5 mV. Itrip = 0.5 mV / 5 Ω = 100 µA. 3.3 V / 4.7 kΩ ≈ 0.70 mA. 나머지 10 kΩ은 0.33 mA. | DIG 평균 1.5~3 mA는 문턱의 15~30배다. 펌웨어에서 정상 동작을 fault로 처리하는지 확인한다. | INA228 §7.6.1.12~13 · SOVL |
| R700·701, C701 | 차동 필터 근사 fc = 1/[2π(R+ + R−)C]. 각 10 Ω을 가정하면 1 nF에서 7.96 MHz, 100 nF에서 79.6 kHz다. | 현재 0 Ω 두 개와 C701 미실장이다. 1 nF 옵션은 TI의 필터 예시 범위 0.1~1 µF보다 작다. 실장 전 신호 대역, 션트·소스 임피던스와 오차를 재검토한다. | INA228 §8.1.4 그림 8-1 · 변경 예시 |
| R708·709 · I²C1 | tr(30~70%) = ln(0.7/0.3)RC ≈ 0.8473RC. 300 ns / (0.8473 × 2.2 kΩ) ≈ 161 pF. LOW 전류 상한은 선당 1.50 mA. | 10개 INA 및 배선의 합산 용량이 필요하다. U720·760·780·790은 SDA 주소 설정으로 주소 MSB에 100 ns 추가 hold가 필요하다. | INA228 §7.5 · I²C Fast-mode |
| 변환 시간과 VRR | T = 1/120 Hz = 8.333 ms. 8.333 / 0.540 = 15.43회, 8.333 / 4.120 = 2.02회. 1 Hz에서는 각각 약 1852회와 243회다. | AVG 1, shunt-only 설정의 명목 변환 수다. 120 Hz에서 한 프레임만 읽으면 시작 위상에 민감하므로 여러 주기를 적산한다. | INA228 §7.6.1.2 · ADC_CONFIG 0xAB28, 0xABE8 |
| 입력 임피던스의 영향 | 분류율 ≈ Rsh/(92 kΩ + Rsh). VCI는 100/92100 = 0.1086%, 150 µA 기준 약 0.163 µA다. | 대표 임피던스로 계산했다. 션트 공차, 바이어스, 온도와 PCB 누설까지 포함한 정확도는 별도 평가한다. | INA228 전기적 특성 RDIFF |

**설계 해석**

ADCRANGE=0: ±163.84mV, CURRENT_LSB=312.5nV/R, SHUNT_CAL=4096을 12채널에 재계산했다. 아래 표의 range는 ADC 범위이고 션트 안전 전류가 아니다.

offset ±1µV를 전류 환산하면 DIG 0.2µA, 3.01Ω 채널 0.332µA, 20Ω 0.05µA, 100Ω 0.01µA이다. LSB가 작다고 이만큼 정확한 것은 아니다. gain·션트 공차·TCR·열기전력·PCB 누설·timebase 오차를 더해야 한다.

92kΩ 대표 차동 입력 임피던스의 분류 영향은 100Ω에서 약0.1086%, 20Ω 0.0217%, 5Ω 0.00543%이다. 대표값으로 계산한 효과이며 정확도 보증 한계가 아니다.

540µs(DIG) / 4.12ms(나머지), AVG=1이다. 120Hz 한 주기에는 각각 약15.4 / 2.02 변환이 들어가며 샘플 위상과 경계를 무시한 단순 평균은 주기 편향을 만들 수 있다. charge 차분과 실제 경과시간을 사용하고 여러 VRR 주기를 포함하도록 한다.

자료 · [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10 · [TI I²C Bus Pullup Resistor Calculation](https://www.ti.com/lit/an/slva689a/slva689a.pdf) — p.3 식 5 및 상승시간 표

[INA228 / SLYS021A 원문](../R2_DATASHEET_REVIEW_008/sources/ina228.pdf) · [TI I²C Bus Pullup Resistor Calculation 원문](sources/slva689a.pdf)

## B8 · VGL 절연 측정

[P09_VGL](../R2_CAPTURE_MCU_016/reference/after/P09_VGL.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| VGL1 · R807 | 예시 30 µA × 20 Ω = 0.6 mV. P = I²R = 0.018 µW. IFS = 163.84 mV / 20 Ω = 8.1920 mA. | 1 µV / 20 Ω = 0.05 µA, 이 전류의 0.167%에 해당한다. 30 µA는 수십 µA의 예시다. 파형이 있으면 발열은 Irms²R로 평가한다. | U820 · INA228 §7.6, §8.2.2.1 · ADCRANGE 0 |
| VGL2 · R847 | 평균 조건 200 µA × 20 Ω = 4 mV. P = I²R = 0.8 µW. IFS = 163.84 mV / 20 Ω = 8.1920 mA. | 1 µV / 20 Ω = 0.05 µA, 이 전류의 0.025%에 해당한다. 범위가 있으면 평균 상단을 적용했다. 파형이 있으면 발열은 Irms²R로 평가한다. | U840 · INA228 §7.6, §8.2.2.1 · ADCRANGE 0 |
| R800 · 예비 부하 | I = 5 V / 220 Ω = 22.73 mA. 22.73 / 200 = 11.36%. P = 5² / 220 = 114 mW. 0.5 W 요구치의 약 23%다. | 정격 10%인 20 mA를 저항만으로 확보하는 전압은 4.4 V다. 실제 최대 RAW 전압에서 P와 온도 감액을 재확인한다. | RFM0505S 선정표 및 경부하 주석 |
| U810 · C810~813 | CIN = COUT = 22 + 0.1 = 22.1 µF 명목. 22 µF의 50%가 남아도 11 µF / 2.2 µF = 5배다. 20 mA 예시에서 (5−3.3) × 20 = 34 mW. | C800·801은 RFM 입력에 있다. C812·813은 절연측 LDO 출력이다. 서로 다른 노드의 용량을 합치지 않는다. R810·822·842 각 LOW 부하는 최대 0.33 mA다. | TPS7A16 §8.2.1.2.1.3, §10.3 |
| R830~833 · I²C3 | 2.2 kΩ에서 0.8473RC는 80 pF일 때 149 ns, 400 pF일 때 746 ns다. 400 kHz의 300 ns 기준으로 허용치는 각각 min(80,161)과 min(400,161) pF다. | 절연기 양쪽 버스를 각각 계산한다. 2차측의 부품 허용 용량 400 pF를 전부 쓰면 이 풀업으로는 상승시간을 넘는다. | ISO1641 §6, §9.2.2 · RC 30~70% |
| VGL 계측 기준 | Vsh = VDUT − VSRC. 예를 들어 −9.996 V − (−10 V) = +4 mV → 4 mV / 20 Ω = +200 µA. VBUS 부하는 10 V / 1 MΩ ≈ 10 µA. | −10 V는 부호 설명용이다. 실제 VGL은 미정이다. 시스템 GND에서 GND_F로 흐르는 VBUS 부하와 DUT 전류를 구분한다. | INA228 전기적 특성 ZVBUS · NT800 |

**설계 해석**

R800 220Ω: 5V 기준22.73mA,113.6mW. RFM 200mA 정격의 약11.4%를 preload한다. 최소부하0 사양이지만 10% 미만에서는 일부 규격을 벗어날 수 있어 preload에 의미가 있다. 0.5W 실제 MPN/온도 정격 확인 필요.

TPS7A16 출력22µF는 2.2µF 최소 권고보다 크지만 DC bias 후 값 확인이 필요하다. RFM 무부하/경부하 출력은 정확한5V가 아니며 기동 때 전압·커패시터 정격도 확인해야 한다.

ISO1641 side1은80pF 제한을 우선 적용한다. 2.2k,80pF의 단순 상승시간은149ns. 일반 400kHz RC 한계161pF만 보고 허용하면 안 된다.

VGL1/2 션트20Ω. VGL2 100–200µA drop2–4mV. VBUS 입력의 대표1MΩ 경로는 |VGL|/1MΩ만큼 소스를 추가 부하하며 DUT 션트 전류와 구분해야 한다.

자료 · [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10 · [ISO164x / SLLSFC2D](https://www.ti.com/lit/ds/symlink/iso1641.pdf) — Table 5-1, §6, §8–10 · [TPS7A16 / SBVS171F](https://www.ti.com/lit/ds/symlink/tps7a16.pdf) — pin functions, §7, §8–10 · [RECOM RFM / Rev.0/2018](https://recom-power.com/pdf/Econoline/RFM.pdf) — p.1–4 · [TI I²C Bus Pullup Resistor Calculation](https://www.ti.com/lit/an/slva689a/slva689a.pdf) — p.3 식 5 및 상승시간 표

[INA228 / SLYS021A 원문](../R2_DATASHEET_REVIEW_008/sources/ina228.pdf) · [ISO164x / SLLSFC2D 원문](../R2_DATASHEET_REVIEW_008/sources/iso1641.pdf) · [TPS7A16 / SBVS171F 원문](../R2_DATASHEET_REVIEW_008/sources/tps7a16.pdf) · [RECOM RFM / Rev.0/2018 원문](../R2_DATASHEET_REVIEW_008/sources/rfm.pdf) · [TI I²C Bus Pullup Resistor Calculation 원문](sources/slva689a.pdf)

## B9 · MOSCATO 내부 PMIC

[ROOT](../R2_CAPTURE_MCU_016/reference/after/ROOT.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| U900 · 입력 예산 | Pin ≈ 3.8 V × IVBAT + 1.8 V × (IVDD1V8 + IVDDI_B). 예를 들어 VBAT 100 mA, 두 1.8 V 입력 합계 10 mA이면 398 mW다. | 예시 부하를 설계값으로 사용하지 않는다. 동일 전원계에서 측정한 합계와 개별 전류는 중복 합산하지 않는다. 내부 PMIC와 수동소자 선정은 제외했다. | U900 논리 핀 1·2·3 · 전력 보존 |
| 공통 출력 · 평균 | AVDDH2의 두 분기가 동시에 해당 조건이면 5~7 mA + 0.4 mA = 5.4~7.4 mA. VGL 합계는 IVGL1 + IVGL2다. | 레일별 전력은 각 전압 크기 × 전류로 더한다. 출력 전압·효율·동시 피크가 없어 12 V 입력 최대값 산출은 보류한다. | R747·767 및 R807·847 · 사용자 전류표 |

**설계 해석**

추후 필요한 인터페이스 정보: VBAT·IO·SYS 소비전류/peak, 양·음 출력 범위, enable sequence, I²C 주소·속도·전원 OFF 상태 입력 허용 조건. 현재 보고서의 전원 예산 공백과 연결된다.

자료 · 현재 source contract 및 사용자 부하 조건



## B10 · 측정 테스트 포인트

[P12_DUT_TEST](../R2_CAPTURE_MCU_016/reference/after/P12_DUT_TEST.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| TP1009~1012 · Kelvin | 공유 배선의 오차 = I × R공유. 3 mA × 10 mΩ = 30 µV. 5 Ω 션트에 포함되면 30 µV / 5 Ω = 6 µA, 즉 0.2%다. | 10 mΩ은 예시다. FORCE와 SENSE가 저항 패드에서 갈라지는지 확인한다. TP1011과 TP1012 사이를 차동으로 본다. | INA228 §10.1 · DIG 연결표 |
| TP1010 · 계측기 부하 | 1.248 V / 10 MΩ = 124.8 nA. 1 µA를 측정 중이라면 12.48%에 해당한다. | 10 MΩ 프로브를 DUT 측과 GND 사이에 연결한 예시다. 슬립 측정 중 프로브를 제거하거나 입력 임피던스를 기록한다. | 옴의 법칙 · 가정한 프로브 입력 |

**설계 해석**

고임피던스 sense/FB node의 probe capacitance·누설도 측정에 영향을 준다. test point에 별도 R/C를 임의 추가하지 않는다.

자료 · 현재 source contract 및 사용자 부하 조건



## B11 · STM32G0B1 MCU

[P10_MCU](../R2_CAPTURE_MCU_016/reference/after/P10_MCU.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| Y1100 · C1107·1108 | CL = C1C2/(C1+C2) + C기생 = 12 × 12 / 24 + C기생 = 6 pF + C기생. CL 목표 10 pF에서 필요한 기생 용량은 4 pF다. | 기생 용량이 2 pF라면 동일한 두 커패시터는 각각 2 × (10−2) = 16 pF가 된다. 변경 예시이며 ESR·구동전력과 발진 여유 검증이 필요하다. | DS13560 HSE · Y1100 BOM의 CL 조건 |
| R1100 · C1109 | τ = 10 kΩ × 100 nF = 1 ms. 외부 RC만 고려하면 70% 도달은 −τ ln(0.3) = 1.20 ms다. | 70%는 예시다. 내부 풀업, 리셋 임계와 POR 동작이 실제 해제 시간을 정한다. SWD 33 Ω은 R드라이버 + 33 Ω과 선로 임피던스를 비교해야 한다. | DS13560 NRST · 지수 충전 |
| 전원과 버스 시간 | 각 전원 핀의 명목 용량 = 4.7 + 0.1 = 4.8 µF. 400 kHz 주기는 2.5 µs, 1 MHz는 1 µs다. 64 MHz라면 각각 160 / 64 클록이다. | VDDIO2와 VDD/VDDA에 각각 근접 배치한다. I²C 커널이 64 MHz인 예시다. TIMINGR 산정에는 필터와 상승·하강 지연, SDA hold를 더한다. | DS13560 그림 15, I²C 특성 · 펌웨어 목표 |
| R1104·1105 · SWD | 선로 50 Ω과 출력저항 17 Ω을 가정하면 필요한 소스 직렬저항은 50 − 17 = 33 Ω이다. | 실장값의 동작 원리를 보여 주는 예시다. SWDIO는 양방향이며 실제 케이블·드라이버의 값은 미확정이다. | 소스 종단 근사 · R1104·1105 |

**설계 해석**

VDD/VDDA 및 VDDIO2에 각각100nF+4.7µF, VBAT100nF. VREF R1103=0Ω /100nF+1µF. 1µF는 VREFBUF 사용 시 요구되는 항목이지 현재 외부 기준 연결에 대한 독립적 필수 조건으로 오해하지 않는다.

Y1100 8MHz CL10pF에 C1107/C1108 12pF이면 series equivalent6pF이다. 목표 CL에는 약4pF stray가 필요하다는 계산일 뿐 PCB·MCU pin capacitance·crystal ESR/drive/startup을 확인한 결과는 아니다.

NRST10k×100nF≈1ms. SWD33Ω은 edge damping 후보이며 케이블·layout 의존. 64MHz/USB HSI48+CRS, I²C TIMINGR와 Fm+ 설정은 코드 빌드·파형 증거가 없어 미검증이다.

자료 · [STM32G0B1 / DS13560 Rev 6](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) — LQFP48 pinout / alternate functions; Fig.15; electrical characteristics · [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10

[STM32G0B1 / DS13560 Rev 6 원문](sources/stm32g0b1.pdf) · [INA228 / SLYS021A 원문](../R2_DATASHEET_REVIEW_008/sources/ina228.pdf)

## B12 · USB 절연 / ESD

[P11_USB](../R2_CAPTURE_MCU_016/reference/after/P11_USB.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| R1200·1201 · CC | 가정한 Rp 56 kΩ, 5 V에서 VCC선 = 5 × 5.1/(56 + 5.1) ≈ 0.417 V. 전류는 5 / 61.1 kΩ ≈ 81.8 µA다. | 플러그 방향에 따라 활성 CC가 다르므로 각 선에 Rd를 둔다. 소스의 광고 전류와 Rp 구현에 따라 전압이 달라진다. | J1200 회로 · 저항식 소스 예시 |
| R1202~1205 · 데이터 선 | ADuM FS 출력 4~20 Ω + 직렬 24 Ω = 선당 28~44 Ω. 12 Mbit/s에서 1 bit = 83.3 ns. | 양쪽 절연 도메인과 D+/D−의 네 저항을 직렬 합산하지 않는다. 실제 선로·커넥터·ESD 기생 용량과 MCU 출력은 별도다. | ADuM4160 Rev E 표 1, p.12 |
| R1207 · attach | HIGH 부하 = 3.3 V / 100 kΩ = 33 µA. 1 µA의 가정 누설은 100 kΩ × 1 µA = 0.1 V를 만든다. | 기본 LOW를 유도한다. C1200~1203은 각 전원 핀에 근접 배치한다. R1206은 USB 실드와 USB_GND를 잇고 절연 경계를 넘지 않는다. | ADuM4160 핀 표, 전원 구성 · 회로 연결 |

**설계 해석**

R1202–R1205 24Ω은 ADuM application의 series termination 구성이다. R1207 100k는 attach 기본 low. 100nF와1µF는 local bypass이며 USB cable 전원과 board 전원을 임의 bridge하지 않는다.

J1200 USB4105-GF-A의 최종 제조사 footprint 치수·실장 land와 ESD pulse 성능은 별도 검증이 남아 있다. 논리적 pin net 일치만으로 USB 신호 무결성·절연 거리 합격을 주장하지 않는다.

자료 · [ADuM4160 / Rev E](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf) — Pin functions; applications / power supply configurations · [TPD2EUSB30 / SLVSAC2G](https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf) — p.3 pin table; application/layout · [TPD1E10B06](https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf) — pin table; electrical/application

[ADuM4160 / Rev E 원문](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf) · [TPD2EUSB30 / SLVSAC2G 원문](../R2_DATASHEET_REVIEW_008/sources/tpd2eusb30.pdf) · [TPD1E10B06 원문](../R2_DATASHEET_REVIEW_008/sources/tpd1e10b06.pdf)

## B13 · MOSCATO 제어 / 1.8V I²C

[P13_MOSCATO_I2C](../R2_CAPTURE_MCU_016/reference/after/P13_MOSCATO_I2C.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| R1300·1302·1304 · EN | 이상적 HIGH에서 V대상 = 1.8 × 10000/(10000+47) = 1.792 V. 47 Ω 강하는 약 8.4 mV. A측 3.3 V / 10 kΩ = 330 µA. | 10 kΩ은 기본 LOW를 만든다. 실제 최저 VOH에서 직렬 강하를 빼고 MOSCATO VIH와 비교해야 한다. | SN74AXC2T45 DIR, VOH · 수신 누설 제외 |
| R1310~1313 · MCU 선택 | Rp = 2.2 × 10/(2.2+10) = 1.803 kΩ. Cmax = 120 ns/(0.8473 × Rp) = 78.6 pF. VOL 0.4 V 가정 시 양측 합계 ≈ (2.9 + 1.4)/1.803 kΩ = 2.38 mA. | J1310과 J1312를 연결한 상태다. 내부 풀업은 대표값이다. 양측 LOW 전압 차와 상승 가속기를 제외한 근사다. | TCA9406 §8~9 · Fm+ 상승시간 |
| J1311 · 외부 선택 | 기본 2.2 kΩ에서 Cmax = 120 ns/(0.8473 × 2.2 kΩ) = 64.4 pF. 장비에도 2.2 kΩ이 있으면 합성 1.1 kΩ, LOW 전류 상한 1.8/1.1k = 1.64 mA. | J1311과 J1312만 연결한다. 외부 장비가 1.8 V인지, 자체 풀업이 있는지에 따라 다시 계산한다. | 헤더 연결표 · 장비 풀업 예시 |

**설계 해석**

TCA 내부10k와 외부2.2k의 병렬은약1.803k. passive RC 근사로1MHz rise120ns이면C≈78.6pF, 외부모드2.2k만이면≈64.4pF이다. 내부 accelerator·케이블·양쪽 sink VOL까지 포함한 확정 규격은 아니다.

두 rail의 pullup 전류가 동작에 관여하므로 저전압측1.8V/2.2k만으로 sink capability를 판단하지 않는다. 외부 장비 자체 pullup 존재·전압·저항도 합산해야 한다.

R1302 47Ω enable series, R1300/R1304 10k 기본 low, C1300/1 및 C1310/1 100nF bypass. MOSCATO 수신 핀의 전원 OFF 허용 조건은 내부 문서가 없어 미확정이다.

자료 · [SN74AXC2T45 / Rev.D](https://www.ti.com/lit/ds/symlink/sn74axc2t45.pdf) — pin functions, Ioff / VCC isolation, direction table · [TCA9406 / SCPS221G](https://www.ti.com/lit/ds/symlink/tca9406.pdf) — Pin functions; electrical characteristics; application · [TI I²C Bus Pullup Resistor Calculation](https://www.ti.com/lit/an/slva689a/slva689a.pdf) — p.3 식 5 및 상승시간 표

[SN74AXC2T45 / Rev.D 원문](../R2_DATASHEET_REVIEW_008/sources/sn74axc2t45.pdf) · [TCA9406 / SCPS221G 원문](sources/tca9406.pdf) · [TI I²C Bus Pullup Resistor Calculation 원문](sources/slva689a.pdf)

## B14 · DUT 헤더 / 확장

[P12_DUT_TEST](../R2_CAPTURE_MCU_016/reference/after/P12_DUT_TEST.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| J1400 · 왕복 배선 | ΔV = I × (R공급 + R귀환). 합계 0.2 Ω 예시에서 3 mA × 0.2 Ω = 0.6 mV. DIG 패드는 1.248 − 0.015 − 0.0006 = 1.2324 V. | 10 cm는 길이 정보뿐이다. 접점·DUT 패턴·공통 GND 전류가 있으면 각 구간 전류로 계산한다. 전환 순간에는 L × di/dt가 추가된다. | J1400.1·2 · 사용자 배선 조건 |
| DIG·VCI · DUT 2.2 µF | Q = CΔV → 2.2 µF × 1.248 V = 2.746 µC, 2.2 µF × 3.01496 V = 6.633 µC. 12.9 ms 선형 충전 예시에서 각각 0.213 / 0.514 mA다. | 이는 충전 평균이다. 이미 켜진 출력에 연결하는 순간은 다른 조건이다. J1401·1403 양전원과 J1402·1404 음전원의 핀 1 극성을 확인한다. | B5와 DUT 외부 커패시터 · Q = CV |

**설계 해석**

10cm jumper와 DUT 내부 trace 저항·인덕턴스는 수치가 없으므로 drop/전환 overshoot에 포함하지 못했다. 평균전류 표만으로 순간 peak와 접점 스트레스를 확정할 수 없다.

DUT2.2µF의 충전은 측정 window 밖이어도 전원·션트 정격 검토 대상이다. Iinitial≈V/R은 source current limit/ESR/배선을 무시한 상한 screening이며 실측 peak가 아니다.

자료 · 현재 source contract 및 사용자 부하 조건



## B15 · LED / 기구 / 보조 TP

[P12_DUT_TEST](../R2_CAPTURE_MCU_016/reference/after/P12_DUT_TEST.svg)

| 항목 | 계산식과 값 대입 | 선정 이유와 적용 한계 | 근거 |
| --- | --- | --- | --- |
| D1500 · 전원 표시 | IF = (5 − 2)/3.3 kΩ = 0.91 mA. PR = (5 − 2)²/3.3 kΩ = 2.73 mW. | 녹색 Vf 2 V 예시다. AUX에서 직접 소비하므로 DUT 션트에는 포함되지 않는다. | R1500 연결 · LED Vf 가정 |
| D1501·1502 · 상태와 오류 | GPIO HIGH 3.3 V 가정. 녹색 Vf 2 V → 1.3/1.5 kΩ = 0.87 mA, 1.13 mW. 적색 Vf 1.8 V → 1.5/1.5 kΩ = 1 mA, 1.50 mW. | 실제 최저 밝기는 (VOH,min−Vf,max)/Rmax로 확인한다. 동시 점등 예시는 합계 1.87 mA다. 기구홀은 치수 검토 대상이다. | R1501·1502 · DS13560 GPIO 특성, Vf 가정 |

**설계 해석**

5V green Vf=2V 예시에서3.3k는0.91mA. 3.3V green Vf=2V에서1.5k는0.87mA. 실제 LED MPN의 Vf·밝기·온도 및 MCU 구동 상태로 재확인해야 한다.

R1500–1502 저항 소비는 위 예시에서 수mW 수준이나 실제 정격은 BOM 구매품으로 확인한다. 기구홀 주변 copper clearance와 chassis 연결 정책은 PCB 항목이다.

자료 · 현재 source contract 및 사용자 부하 조건



## 분압 설정 계산

0.1% 저항만의 양의 worst-case 변화와 FB bias screening을 분리했다. IC 자체 출력 정확도와 line/load/온도 조건이 별도로 남으므로 이 표를 합격 범위로 읽으면 안 된다.

| rail | Rtop_refs | Rtop_ohm | Rbottom_ref | Rbottom_ohm | nominal_V | divider_uA | resistor_0p1pct_plus_mV | LDO_100nA_bias_screen_mV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AUX | R200+R201 | 525000.0 | R202 | 100000.0 | 5.0 | 8.0 | 8.408408 | LDO 값 적용 제외 |
| VBAT | R300+R301 | 375000.0 | R302 | 100000.0 | 3.8 | 8.0 | 6.006006 | LDO 값 적용 제외 |
| CTRL | R400+R401 | 31250.0 | R402 | 10000.0 | 3.3 | 80.0 | 5.005005 | 3.125 |
| DIG | R500 | 5600.0 | R502 | 10000.0 | 1.248 | 80.0 | 0.896897 | 0.56 |
| VDDI | R520+R521 | 12626.0 | R522 | 10000.0 | 1.81008 | 80.0 | 2.022182 | 1.2626 |
| VCI | R540+R541 | 27687.0 | R542 | 10000.0 | 3.01496 | 80.0 | 4.434354 | 2.7687 |
| IO | R600 | 5000.0 | R602 | 10000.0 | 1.2 | 80.0 | 0.800801 | 0.5 |
| SYS | R620+R621 | 12500.0 | R622 | 10000.0 | 1.8 | 80.0 | 2.002002 | 1.25 |

## 12채널 정적 계산

단위: 전류 µA, drop mV, ADC range mA, offset 환산 µA, LSB nA, 션트 손실 µW. 최대 평균전류에서 계산한 손실이며 startup/short pulse rating 판정이 아니다.

| rail | IC | shunt | R_ohm | average_uA | drop_mV | full_scale_mA | offset_equiv_uA | LSB_nA | shunt_power_uW_at_max_average | address |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VDDI_DIG | U700 | R507 | 5.0 | 1500–3000 | 7.5–15 | 32.768 | 0.2 | 62.5 | 45.0 | I2C1:0x40 |
| VDDI | U710 | R527 | 20.0 | 500–500 | 10–10 | 8.192 | 0.05 | 15.625 | 5.0 | I2C1:0x41 |
| VCI | U720 | R547 | 100.0 | 150–150 | 15–15 | 1.6384 | 0.01 | 3.125 | 2.25 | I2C1:0x42 |
| AVDDH1 | U730 | R737 | 3.01 | 400–400 | 1.204–1.204 | 54.431894 | 0.332226 | 103.820598 | 0.4816 | I2C1:0x43 |
| AVDDH2_S_O | U740 | R747 | 3.01 | 5000–7000 | 15.05–21.07 | 54.431894 | 0.332226 | 103.820598 | 147.49 | I2C1:0x44 |
| VGH1 | U750 | R757 | 3.01 | 수십 (미확정) | 미확정 | 54.431894 | 0.332226 | 103.820598 | 미확정 | I2C1:0x45 |
| VGL1 | U820 | R807 | 20.0 | 수십 (미확정) | 미확정 | 8.192 | 0.05 | 15.625 | 미확정 | I2C3:0x40 |
| AVDDH2_GM | U760 | R767 | 3.01 | 400–400 | 1.204–1.204 | 54.431894 | 0.332226 | 103.820598 | 0.4816 | I2C1:0x46 |
| VGH2 | U770 | R777 | 3.01 | 수십 (미확정) | 미확정 | 54.431894 | 0.332226 | 103.820598 | 미확정 | I2C1:0x47 |
| VDDI_LPDP | U780 | R787 | 20 | 200–200 | 4–4 | 8.192 | 0.05 | 15.625 | 0.8 | I2C1:0x48 |
| VDDI_OSC | U790 | R797 | 20 | 300–300 | 6–6 | 8.192 | 0.05 | 15.625 | 1.8 | I2C1:0x49 |
| VGL2 | U840 | R847 | 20 | 100–200 | 2–4 | 8.192 | 0.05 | 15.625 | 0.8 | I2C3:0x41 |

## 계산식과 측정 해석

- VOUT=0.8×(1+Rtop/Rbottom). 0.1% 두 저항의 ratio worst case는1.001/0.999. 기준전압·FB bias·온도 오차는 별도로 포함한다. IFB screening은 ±100nA×Rtop이며 데이터시트 시험 조건에 종속된다.
- Vdrop=I×R; Pshunt=I²R; INA range=163.84mV/R; offset 환산=1µV/R. 전체 측정 오차는 offset만으로 확정되지 않는다.
- Iaverage=(Qend−Qstart)/(tend−tstart). charge 레지스터 부호·LSB·overflow·일관된 read와 실제 시간 경계를 처리해야 한다. 변환 속도와 MCU read 속도는 별개이다.
- DUT capacitor 충전/방전 때문에 Iboard−IDUT의 구간 평균은 C×(Vend−Vstart)/T이다. 2.2µF, endpoint 차10mV 예시라면1초에22nA,1/120초에2.64µA이다. 이것은 실제 오차 보증값이 아니라 경계 전하 영향 예시이다. 온·오프 제외와 별개로 VRR 구간 경계가 중요하다.
- INA의 timebase·charge 정확도는 full-scale 조건과 실제 reading-relative 오차를 구분한다. 미소 전류에서 “charge±1%니까 전류도±1%”라고 해석하지 않는다.
- Fault screening: 정상 평균전류의 I²R이 작더라도 DUT capacitor 기동이나 short의 에너지가 작다고 결론낼 수 없다. 전원 current limit, pulse duration, shunt pulse curve가 필요하다.

## 최종 설계 판단 제안

현 승인 구조인 DIG5Ω/SRC, VCI·VDDI SRC, 12채널, VGL polling, 3버스 MCU 구조는 유지하면서 H01–H10을 닫는 순서를 권한다. R013 분압 변경은 적용 완료했다. 입력 필터는 기존 DNP 상태다. 우선 실제 MLCC/션트 MPN·부하/허용전압을 확정하고, FB 오차와 전원 예산을 계산한 뒤 필요한 변경만 사용자와 결정한다.

회로 수정 없이 진행 가능한 항목은 G0B1 firmware timing 구현·검증, 실제 부품 구매사양 수집, PCB 업체의 Kelvin/열/return/절연 검토이다. 회로가 연결된다는 사실과 실제 제작 후 성능 보장은 구분한다.

## 파일과 재현성

- `REVIEW.html`: 보기용 보고서, 단계/블록 이동·검색·인쇄.
- `REVIEW_KO.md`: GitHub에서 읽는 같은 내용.
- `COMPONENT_INVENTORY.csv`: 가상 부품 포함 전체 계약 부품의 값·MPN·실장·pin net 목록.
- `RC_INVENTORY.csv`: R/C/L만 추출한 목록. 개별 구매 사양은 Rating/MPN과 함께 확인.
- `CHANNEL_CALCULATIONS.csv`: 12채널 정적 계산.
- `DIVIDER_CALCULATIONS.csv`: 실제 저항값에서 다시 계산한 8개 전원 설정과 공차 민감도.
- `OPEN_ITEMS.csv`: 미해결 항목과 닫기 위한 증거.
- `INPUT_SHA256.json`, `SOURCE_MANIFEST.json`, `VALIDATION.json`: 검토 기준 파일·자료·자동 대조 결과.

## 데이터시트 출처

- [TPS2660 / SLVSDG2G](https://www.ti.com/lit/ds/symlink/tps2660.pdf) — §6, §7.5, §9.3, application/layout; [PDF 원문](../R2_DATASHEET_REVIEW_008/sources/tps2660.pdf)
- [TPS6213x / SLVSAG7F](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) — §9.2.2, Table 9-2, layout; [PDF 원문](../R2_DATASHEET_REVIEW_008/sources/tps62130a.pdf)
- [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3; [PDF 원문](../R2_DATASHEET_REVIEW_008/sources/tps7a90.pdf)
- [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10; [PDF 원문](../R2_DATASHEET_REVIEW_008/sources/ina228.pdf)
- [ISO164x / SLLSFC2D](https://www.ti.com/lit/ds/symlink/iso1641.pdf) — Table 5-1, §6, §8–10; [PDF 원문](../R2_DATASHEET_REVIEW_008/sources/iso1641.pdf)
- [TPS7A16 / SBVS171F](https://www.ti.com/lit/ds/symlink/tps7a16.pdf) — pin functions, §7, §8–10; [PDF 원문](../R2_DATASHEET_REVIEW_008/sources/tps7a16.pdf)
- [RECOM RFM / Rev.0/2018](https://recom-power.com/pdf/Econoline/RFM.pdf) — p.1–4; [PDF 원문](../R2_DATASHEET_REVIEW_008/sources/rfm.pdf)
- [SN74AXC2T45 / Rev.D](https://www.ti.com/lit/ds/symlink/sn74axc2t45.pdf) — pin functions, Ioff / VCC isolation, direction table; [PDF 원문](../R2_DATASHEET_REVIEW_008/sources/sn74axc2t45.pdf)
- [TPD2EUSB30 / SLVSAC2G](https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf) — p.3 pin table; application/layout; [PDF 원문](../R2_DATASHEET_REVIEW_008/sources/tpd2eusb30.pdf)
- [TPD1E10B06](https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf) — pin table; electrical/application; [PDF 원문](../R2_DATASHEET_REVIEW_008/sources/tpd1e10b06.pdf)
- [Same Sky PJ-102AH](https://www.sameskydevices.com/product/resource/pj-102ah.pdf) — mechanical/pin drawing; [PDF 원문](../R2_DATASHEET_REVIEW_008/sources/pj102.pdf)
- [TI I²C Bus Pullup Resistor Calculation](https://www.ti.com/lit/an/slva689a/slva689a.pdf) — p.3 식 5 및 상승시간 표; [PDF 원문](sources/slva689a.pdf)
- [TCA9406 / SCPS221G](https://www.ti.com/lit/ds/symlink/tca9406.pdf) — Pin functions; electrical characteristics; application; [PDF 원문](sources/tca9406.pdf)
- [STM32G0B1 / DS13560 Rev 6](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) — LQFP48 pinout / alternate functions; Fig.15; electrical characteristics; [PDF 원문](sources/stm32g0b1.pdf)
- [ADuM4160 / Rev E](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf) — Pin functions; applications / power supply configurations; [PDF 원문](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf)
