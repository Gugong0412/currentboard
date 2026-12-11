# KiCad012 / Capture015 — Application 및 R·C 검토 보고서

**판정: 제작 승인 보류.** 현재 연결과 명목값에서 확인한 일관성은 있지만, 구매 사양·전압 오차·전원/열 예산·펌웨어 timing·PCB 조건이 닫히지 않았다. 이 보고서는 검토 결과이며 회로 변경 지시서가 아니다. 회로·BOM·firmware 원본은 변경하지 않았다.

## 읽는 순서와 범위

1. **Application 적합성:** B1–B15에서 전원/기준점, IC pin, feedback, NC, 보호·통신 구조를 검토한다.
2. **R·C 값의 목적 적합성:** 같은 블록 순서로 설정값·계산·오차·열·측정 영향을 검토한다.

기준: R2_REPAIRED_012, R2_CAPTURE_MCU_015, baseline commit `b2127f6406cd9e14fc32f37d44a7afb18d1d1f8c`. MOSCATO 내부는 제외한다. 소스 계약·native XML·펌웨어 정의 및 공식 데이터시트를 대조했다. 기존 검증은 37 sheets / physical components 385 / checks 8599 / ERC 0이며 이번 문서 작업에서 ERC를 새로 실행했다는 의미가 아니다. ERC 0은 application/제작성능 합격과 다르다.

명목 계산은 조건을 명시한 screening이다. “조건부 유지”는 실물 동작 보장이 아니다. 전체 부품 표는 연결·값 추적용이며 모든 저항/커패시터 구매품의 개별 제조사 qualification을 마쳤다는 뜻이 아니다.

## 적용한 사용자 조건

- 평균 측정은 전원 안정화 후부터 종료 전까지, sleep 포함. sleep≈0은 전원 OFF가 아니다.
- DIG 1.24V / 5Ω / SRC feedback, VDDI 1.8V SRC, VCI 3.0V SRC. DIG·VCI DUT capacitor 각2.2µF. 엄격한 ±10mV transient 조건은 철회된 기준이다.
- 점퍼 약10cm + 미상 DUT routing, VRR120Hz 또는1Hz. 평균 전류를 peak 전류로 대체하지 않는다.
- 12채널·VGL polling·MCU3개 I²C·MOSCATO1.8V interface·DDI RESET 삭제 기준 유지.

## 우선 확인할 항목

| ID | 영역 | 항목 | 닫기 위해 필요한 것 | 현재 제안 |
| --- | --- | --- | --- | --- |
| H01 | 구매/PCB | R507 5Ω 및 기타 미확정 MPN | 실제 제조사·공차·TCR·pulse/derating 사양 확보 | 승인된5Ω 값 유지; 임의 대체하지 않음 |
| H02 | 전원 정확도 | TPS7A90 고저항 분압 | 목표 DUT 전압 범위와 FB bias/전체 tolerance budget 결정 | 분압 저항 저감은 사용자와 논의 후 결정 |
| H03 | 입력 보호 | TVS + OVP +17V buck 협조 | 예상 surge waveform·차단 지연·clamp 전압 검증 | 현재 정상12V 동작과 surge 합격을 구분 |
| H04 | 구매/PCB | MLCC 유효 용량 / 인덕터 / 열 | DC bias curve, ESR, Isat, 최대 부하와 PCB 열조건 확보 | 명목 용량만으로 안정성 확정 금지 |
| H05 | 펌웨어 | G0B1 3버스와 INA SDA strap | TIMINGR·AF·Fm+·추가100ns hold·UCPD 초기화 검증 | 회로 수정 없이 먼저 firmware 검증 가능 |
| H06 | 펌웨어 | DIG100µA ALERT | activity 알림인지 과전류 fault인지 의미 결정 | 현재 threshold를 하드웨어 결함으로 단정하지 않음 |
| H07 | 측정 | charge 평균 / near-zero 오차 | 시간창·overflow·단위·timebase·영점 보정과 누설 예산 | 정상+sleep 포함, startup/shutdown 제외 |
| H08 | 사용조건 | peak / rail tolerance / MOSCATO 부하 | 평균값 외 최대 순간·허용전압·부하 예산 확보 | MOSCATO 내부회로는 사용자 작성 |
| H09 | PCB | Kelvin / floating / USB / crystal | 실제 copper, isolation, return, crystal 부하/시동 검토 | 회로 연결검사와 PCB 적합성 구분 |
| H10 | 인터페이스 | MOSCATO1MHz jumpers | 케이블 capacitance·외부 pullup·VOL·OFF-state 확인 | 필요 시400kHz부터 검증; 속도 변경은 논의 |

# 1. Datasheet application 대조

## B1 · 12V 입력 보호

**조건부: 정상 12V 연결은 일관됨. 과도 입력 보호 협조는 제작 전 검토 필요.**

U100 TPS26600의 IN 1·2와 OUT 15·16, RTN 8 및 EP 17, 시스템 GND 9를 구분한 연결이다. MODE 6은 RTN으로 연결되어 active current limiting + auto-retry이다. 전자식 차단 후 영구 OFF로 해석하면 안 된다. SHDN은 내부 기본 동작에 맡긴 NC 구성이다.

UVLO·OVP·ILIM·dVdT 소자는 RTN 기준이다. PWR_RTN은 내부 보호 FET 기준점으로 보드 GND와 임의로 단락하지 않는다. FLT는 open-drain이므로 MCU 전압인 CTRL_3V3에 R104 10k로 풀업한 구성이 맞다.

J100의 switch 접점 3은 미사용이다. 실제 잭 도면과 플러그 극성 확인은 조립 검사 항목으로 유지한다. PWR_FLAG는 ERC용 가상 심볼이며 실물 부품·전원 공급 기능이 아니다.

근거: [TPS2660 / SLVSDG2G](https://www.ti.com/lit/ds/symlink/tps2660.pdf) — §6, §7.5, §9.3, application/layout · [Same Sky PJ-102AH](https://www.sameskydevices.com/product/resource/pj-102ah.pdf) — mechanical/pin drawing

회로 참조: [P01_INPUT_AUX](../R2_CAPTURE_MCU_015/reference/after/P01_INPUT_AUX.svg)

## B2 · AUX 5V buck

**조건부 유지: 분압값은 맞음. 총부하·인덕터·MLCC 구매 사양 확정 필요.**

U200의 AVIN/PVIN, PGND/AGND/EP, SW 1·2·3 묶음과 VOS=AUX_5V가 맞물린다. FSW·DEF=GND, EN=입력으로 상시 기동한다. PG는 CTRL_3V3 풀업이다.

L200 2.2µH와 C203/C204 22µF×2는 출력 LC이다. VOS·FB는 SW 노이즈와 분리해 출력 커패시터에서 취하는 배치가 필요하다.

근거: [TPS6213x / SLVSAG7F](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) — §9.2.2, Table 9-2, layout

회로 참조: [P01_INPUT_AUX](../R2_CAPTURE_MCU_015/reference/after/P01_INPUT_AUX.svg)

## B3 · VBAT 3.8V buck

**조건부 유지: 값 설정은 일관됨. MOSCATO 부하 예산은 미확정.**

U300은 U200과 같은 계열 연결이며 EN은 MCU 제어, R304 100k로 기본 OFF이다. PG는 출력 정상 범위를 나타내는 open-drain 신호이며 정밀 전압계가 아니다.

R305는 VBAT와 GND 사이 bleeder이다. EN OFF 후 잔류 전하 방전과 무부하 상태를 보조하며, 이 저항이 없으면 동작하지 않는다는 뜻은 아니다.

근거: [TPS6213x / SLVSAG7F](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) — §9.2.2, Table 9-2, layout

회로 참조: [P02_VBAT_CTRL](../R2_CAPTURE_MCU_015/reference/after/P02_VBAT_CTRL.svg)

## B4 · CTRL 3.3V

**검토 필요: 연결은 일관됨. 고저항 FB 정확도와 CTRL 총전류·열 예산 확정 필요.**

U400 TPS7A90은 AUX_5V에서 3.3V를 만든다. 12V는 이 LDO 입력 범위 밖이므로 5V 사용은 적절하다. OUT·IN 복수 핀과 EP/GND 연결, SS_CTRL=GND, EN=AUX_5V 구성을 확인했다.

PG R404 10k 풀업, NR/SS C405 100nF, C406 100pF DNP이다. DNP feedforward는 안정성 필수 누락으로 판정하지 않는다.

근거: [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3

회로 참조: [P02_VBAT_CTRL](../R2_CAPTURE_MCU_015/reference/after/P02_VBAT_CTRL.svg)

## B5 · DIG / VDDI / VCI

**유지 제안: 승인된 SRC feedback/5Ω 구조. 구매 부품·DUT 허용 범위 및 peak 전류 확정은 필요.**

현재 실장은 DIG R505 DNP/R506 FIT, VDDI R525 DNP/R526 FIT, VCI R545 DNP/R546 FIT이다. 세 레일 모두 SRC feedback이다. DUT remote feedback으로 읽으면 안 된다.

DIG R507=5Ω, VDDI R527=20Ω, VCI R547=100Ω이다. SRC 출력 커패시터와 DUT의 2.2µF는 션트로 분리된다. DUT-side feedback 루프는 현재 구성에 포함되지 않는다.

SRC feedback은 케이블·DUT 커패시터를 원격 제어 루프에 직접 넣는 부담을 줄이지만 load-step 오차와 release overshoot까지 증명하지 않는다. LDO가 전류를 능동적으로 sink하지 않는 점도 남는다.

근거: [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3 · [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10

회로 참조: [P03_DIG](../R2_CAPTURE_MCU_015/reference/after/P03_DIG.svg) · [P04_VDDI_GROUP](../R2_CAPTURE_MCU_015/reference/after/P04_VDDI_GROUP.svg) · [P05_VCI](../R2_CAPTURE_MCU_015/reference/after/P05_VCI.svg)

## B6 · IO 1.2V / SYS 1.8V

**조건부 유지: 값 설정 일관됨. MOSCATO 부하와 열 예산 필요.**

U600/U620 TPS7A90의 공통 application은 B4/B5와 같다. SYS_1V8은 MOSCATO I²C 저전압측과 enable translator에도 공급된다. MOSCATO 내부 부하가 없어 총전류는 확정하지 않았다.

근거: [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3

회로 참조: [P06_IO_SYS](../R2_CAPTURE_MCU_015/reference/after/P06_IO_SYS.svg)

## B7 · 양전압 10채널 측정

**검토 필요: 입력·주소 원리는 일관됨. 타이밍·ALERT 의도·평균 알고리즘과 오차 예산 확정 필요.**

U700–U790 IN+는 SRC, IN−는 DUT Kelvin sense이며 VBUS는 SRC이다. ADC_CONFIG MODE A는 continuous shunt-only이므로 전압·power 레지스터가 계속 갱신된다고 가정하면 안 된다.

Rxx0/Rxx1=0Ω FIT, Cxx1=1nF DNP: 현재 차동 입력 필터는 없다. VS의 100nF+1µF는 전원 decoupling이지 차동 입력 필터가 아니다. 필터 추가는 파형·오차 요구를 확인한 뒤 논의할 변경이다.

A0/A1의 SDA strap은 INA228에서 허용되는 주소 선택이다. 그러나 SDA를 strap에 쓴 채널은 주소 MSB 관련 추가 100ns hold 조건을 만족해야 한다. GPIO 배치가 맞다는 것과 MCU TIMINGR 검증은 다르다.

ALERT와 polling은 데이터를 읽는 방법이고 charge accumulation은 적산 방식이다. ALERT가 없는 채널도 charge 기반 평균 계산 가능하다. 현재 DIG SOVL=100은 약100µA이므로 active 구간에서 넘을 수 있다. 의도가 activity 검출인지 fault 차단인지 먼저 정해야 한다.

근거: [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10

회로 참조: [P03_DIG](../R2_CAPTURE_MCU_015/reference/after/P03_DIG.svg) · [P04_VDDI_GROUP](../R2_CAPTURE_MCU_015/reference/after/P04_VDDI_GROUP.svg) · [P05_VCI](../R2_CAPTURE_MCU_015/reference/after/P05_VCI.svg) · [P07_ANALOG](../R2_CAPTURE_MCU_015/reference/after/P07_ANALOG.svg) · [P08_VGH](../R2_CAPTURE_MCU_015/reference/after/P08_VGH.svg)

## B8 · VGL 절연 측정

**조건부: floating 구조 일관됨. VGL 전압 범위·bus capacitance·기동 사양 필요.**

GND_F는 VGL_SRC에 연결되는 floating 기준이다. 시스템 GND로 합치면 안 된다. U820/U840 IN+=DUT, IN−=SRC로 음전원 부하 전류의 부호를 맞추며 VBUS=system GND이다. 음전압 크기는 INA228의 허용 입력 범위 안이어야 한다.

RFM0505S → TPS7A1633 → INA228/ISO1641의 절연측을 공급한다. ISO1641 side1은 MCU, side2는 floating 영역이다. SCL 전달 방향 때문에 임의 clock-stretch 확장 장치에 일반 양방향 절연기처럼 쓰지 않는다.

VGL1/2 ALERT는 MCU에 연결하지 않는 polling 구성을 유지한다. I²C3 주소 0x40/0x41은 I²C1의 같은 주소와 충돌하지 않는다.

근거: [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10 · [ISO164x / SLLSFC2D](https://www.ti.com/lit/ds/symlink/iso1641.pdf) — Table 5-1, §6, §8–10 · [TPS7A16 / SBVS171F](https://www.ti.com/lit/ds/symlink/tps7a16.pdf) — pin functions, §7, §8–10 · [RECOM RFM / Rev.0/2018](https://recom-power.com/pdf/Econoline/RFM.pdf) — p.1–4

회로 참조: [P09_VGL](../R2_CAPTURE_MCU_015/reference/after/P09_VGL.svg)

## B9 · MOSCATO 내부 PMIC

**범위 제외: 내부 회로는 미검토. 외부 인터페이스는 B3/B6/B13에서 검토.**

U900은 placeholder이다. 회사 보안 회로를 추정하거나 내부 application 적합 판정을 내리지 않았다. 사용자가 별도로 작성할 범위이다.

근거: 현재 source contract / 제조사 IC application 대상 아님

회로 참조: [ROOT](../R2_CAPTURE_MCU_015/reference/after/ROOT.svg)

## B10 · 측정 테스트 포인트

**PCB 확인 필요: 프로브 기준점 표기와 Kelvin 배치 검사.**

SRC/DUT/Kelvin 및 PWR_RTN/GND_F 등의 probe point는 같은 전압으로 보이더라도 모두 같은 GND가 아니다. earth-grounded 오실로스코프 ground clip으로 두 기준점을 연결하면 절연/보호 경로를 우회한다.

TP 존재는 Kelvin routing을 보장하지 않는다. 실제 션트 pad에서 sense pair가 분기되고 load current가 sense trace를 흐르지 않도록 PCB 검사해야 한다.

근거: 현재 source contract / 제조사 IC application 대상 아님

회로 참조: [P12_DUT_TEST](../R2_CAPTURE_MCU_015/reference/after/P12_DUT_TEST.svg)

## B11 · STM32G0B1 MCU

**검토 필요: 신규 MCU pin application 대조 완료 범위와 펌웨어 미검증을 구분.**

U1100 STM32G0B1CBT6 GP LQFP48 기준: VBAT4, VREF5, VDD/VDDA6, VSS7, VSS30, VDDIO2 31 연결을 대조했다. F072용 pinout/firmware를 그대로 재사용하면 안 된다.

I²C1 PB6/7 AF6=INA 양전압; I²C2 PB10/11 AF6=MOSCATO; I²C3 PA7/6 AF9=VGL. 핀 배치 차원의 세 버스는 일관되나 실행 firmware 검증은 아니다.

PA14 SWCLK/BOOT0는 option-byte 정책이 필요하다. NRST는 유지하고 DDI RESET은 삭제되어 J1400.11 NC이다. UCPD dead-battery 기능이 재사용 GPIO에 영향을 주지 않도록 초기화 설정을 확인해야 한다.

근거: [STM32G0B1 / DS13560 Rev 6](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) — LQFP48 pinout / alternate functions; Fig.15; electrical characteristics · [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10

회로 참조: [P10_MCU](../R2_CAPTURE_MCU_015/reference/after/P10_MCU.svg)

## B12 · USB 절연 / ESD

**조건부 유지: 논리 application 일관됨. 커넥터 제조사 도면·USB layout/ESD 검토 필요.**

ADuM4160 USB측은5V VBUS/internal3.3V, MCU측 VBUS2/VDD2는CTRL_3V3로 regulator bypass 구성이다. USB_GND와 보드GND 분리, FS 설정과 attach 제어를 대조했다. 이 부품은 USB full-speed이며 high-speed480Mbps용이 아니다.

USB-C CC1/CC2 각각5.1k Rd, SBU NC, D+/D− 중복 접점 연결이다. TPD2EUSB30의 두 data/GND와 TPD1E10B06 보호 연결을 확인했다. 케이블 쪽에 가까운 ESD return·차동 routing은 PCB 검토가 필요하다.

근거: [ADuM4160 / Rev E](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf) — Pin functions; applications / power supply configurations · [TPD2EUSB30 / SLVSAC2G](https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf) — p.3 pin table; application/layout · [TPD1E10B06](https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf) — pin table; electrical/application

회로 참조: [P11_USB](../R2_CAPTURE_MCU_015/reference/after/P11_USB.svg)

## B13 · MOSCATO 제어 / 1.8V I²C

**조건부 유지: 1.8V 변환 구조 적절. 1MHz 케이블 동작과 전원 sequence는 확인 필요.**

U1300 SN74AXC2T45의 A=3.3V, B=1.8V, DIR=3.3V로 enable A→B 전송이다. 미사용 A2는GND, B2는NC로 부동 입력을 피한다.

U1310 TCA9406 A=SYS_1V8, B=CTRL_3V3, OE=SYS_1V8은 해당 rail 범위와 OE 기준에 맞는다. VCCA≤VCCB 조건을 따른다.

J1310 MCU / J1311 외부1.8V / J1312 MOSCATO 입력의 SDA/SCL은 별도 net이다. 점퍼는 target을 한 master에만 연결한다. 외부 모드에서 MCU와 동시에 연결하면 multi-master 보장이 생기는 것이 아니다.

근거: [SN74AXC2T45 / Rev.D](https://www.ti.com/lit/ds/symlink/sn74axc2t45.pdf) — pin functions, Ioff / VCC isolation, direction table · [TCA9406 / SCPS221G](https://www.ti.com/lit/ds/symlink/tca9406.pdf) — Pin functions; electrical characteristics; application

회로 참조: [P13_MOSCATO_I2C](../R2_CAPTURE_MCU_015/reference/after/P13_MOSCATO_I2C.svg)

## B14 · DUT 헤더 / 확장

**추가 정보 필요: harness와 DUT 전압·peak 조건 확정.**

J1400–J1404의 SRC와 DUT net 분리 및 삭제된 DDI RESET의 NC 상태를 기준으로 검토한다. 헤더의 GND, VGL 음전원, 보조 전원을 혼동하지 않도록 PCB와 harness 양쪽에 pin1·극성 표시가 필요하다.

근거: 현재 source contract / 제조사 IC application 대상 아님

회로 참조: [P12_DUT_TEST](../R2_CAPTURE_MCU_015/reference/after/P12_DUT_TEST.svg)

## B15 · LED / 기구 / 보조 TP

**조건부 유지: LED 정확한 MPN·기구/layout 검토 필요.**

표시 LED는 전원/상태 표시이며 precision power-good 판정의 대체가 아니다. 기구홀·로고·TP에는 IC application datasheet 합격이라는 표현을 적용하지 않는다.

근거: 현재 source contract / 제조사 IC application 대상 아님

회로 참조: [P12_DUT_TEST](../R2_CAPTURE_MCU_015/reference/after/P12_DUT_TEST.svg)

# 2. R·C 값 및 설계 목적 대조

## B1 · 12V 입력 보호

R100 110k / R101 4.99k / R102 10k: 1.19V 기준 UVLO≈9.922V, OVP≈14.874V. 정확한 동작 범위에는 기준전압·저항 공차가 추가된다. R103 8.06k는 약 1.489A 제한을 설정한다.

C101 100nF: 4.7µA와 gain 24.6의 대표값에서 12V 상승 약 10.38ms. C102 47µF만 충전해도 약 54.3mA이며 실제 돌입전류는 downstream 입력 커패시터·부하까지 더해야 한다.

D100 SMBJ18CA의 기록된 29.2V clamp는 downstream TPS62130A의 17V 동작 상한을 직접 보장하지 않는다. OVP 차단 지연·surge 파형·TVS 공차를 포함한 협조가 미확정이다. 18V 표시는 18V로 clamp한다는 뜻이 아니다.

근거: [TPS2660 / SLVSDG2G](https://www.ti.com/lit/ds/symlink/tps2660.pdf) — §6, §7.5, §9.3, application/layout · [Same Sky PJ-102AH](https://www.sameskydevices.com/product/resource/pj-102ah.pdf) — mechanical/pin drawing

## B2 · AUX 5V buck

R200 523k + R201 2k / R202 100k: 0.8×(1+525/100)=5.000V. AUX_5V_FB_MID는 525k를 표준값 두 개로 만든 중간 접속일 뿐 별도 제어 신호가 아니다.

C205 3.3nF의 대표 soft-start는 약 1.056ms. 12V·2.5MHz·2.2µH에서 인덕터 리플 약 0.530A p-p. 3A 부하를 가정하면 peak 약 3.265A이며 이는 실제 부하 확정값이 아니다.

44µF 명목 출력은 데이터시트의 22–47µF 예시 영역에 가깝지만 실제 MPN의 유효 용량·ESR 및 인덕터 포화전류를 확인해야 한다. XFL4020-222MEC의 정격을 이 보고서에서 새로 확정하지 않았다.

근거: [TPS6213x / SLVSAG7F](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) — §9.2.2, Table 9-2, layout

## B3 · VBAT 3.8V buck

R300 374k + R301 1k / R302 100k → 3.800V. R305 1k는 정상 시 3.8mA / 14.44mW를 계속 소비한다.

C303/C304 44µF만 고려하면 R305와 τ=44ms, 10%까지 약 101ms. 실제 방전은 PMIC 부하·커패시터 유효값에 따라 달라진다.

C305 3.3nF → 대표 soft-start 1.056ms. 인덕터 리플 약 0.472A p-p; 3A 가정 peak 3.236A. MOSCATO 소비전류가 없으므로 열·포화 여유 확정 불가.

근거: [TPS6213x / SLVSAG7F](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) — §9.2.2, Table 9-2, layout

## B4 · CTRL 3.3V

R400 464k+R401 4.75k / R402 150k → 3.300V. FB bias ±100nA 조건을 단순 적용하면 최대 ±46.875mV 민감도이다. 실제 5V 입력에서 그 오차가 발생한다고 단정하지 않지만 150k 분압은 bias에 민감하다.

C400/C401 입력 22µF×2, 출력 22µF×2와 bypass. DC bias·온도 후 유효 용량을 확인해야 한다. NR/SS 대표 기동 12.9ms, C±10% 및 4–9µA 범위 조합 시 약 8–22ms이다.

손실은 (5−3.3)×Iout + IQ 항이다. 100mA면 약 170mW, 300mA면 510mW, 500mA면 850mW. MCU·10개 INA·하위 LDO 부하를 합산하고 PCB 열저항으로 접합온도를 계산해야 한다.

근거: [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3

## B5 · DIG / VDDI / VCI

DIG 82.5k/150k → 1.240V. 1.5–3mA에서 5Ω drop 7.5–15mV, DUT 1.2325–1.225V(정적·이상적). 대부분 <1.5mA라는 후속 설명은 drop을 줄이지만 peak 상한을 확정하지 않는다.

VDDI 187k+499Ω/150k → 1.799995V, 500µA에서 DUT≈1.790V. LPDP 200µA는 자체 20Ω에서 4mV, OSC 300µA는 자체 20Ω에서 6mV 하강한다. 세 분기 전류를 하나의 션트에 모두 흘린 것으로 계산하지 않는다.

VCI 412k+499Ω/150k → 2.999995V. 150µA·100Ω에서 15mV drop, DUT≈2.985V. 2.2µF×R의 단순 τ는 DIG 11µs / VCI 220µs이며 안정성 판정값이 아니다.

분압의 ±100nA 민감도는 DIG ±8.25mV, VDDI ±18.75mV, VCI ±41.25mV이다. 션트 drop만으로 DUT 정확도를 산정하면 안 된다. R507 구매 MPN은 TBD이며 정격·공차·TCR은 요구 사양이다.

엄격한 ±10mV 전환 순간 조건은 철회된 기준으로 취급했다. 원래 조건을 다시 요구하면 현 DIG 5Ω SRC 구성의 합격을 주장할 수 없다.

근거: [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3 · [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10

## B6 · IO 1.2V / SYS 1.8V

IO 75k/150k → 1.200V; SYS 187k+499Ω/150k → 1.799995V. bias 민감도 각각 ±7.5mV / ±18.75mV.

입력 10µF+100nF, 출력 22µF×2, NR/SS 100nF, feedforward 100pF DNP. 데이터시트 10µF 명목 권고는 50% derating 가정을 포함하므로 10µF 표기만 보고 미달이라고 하지 않는다. 실제 effective C는 별도 확인한다.

3.3V 입력에서 100mA 예시 손실 IO 약210mW / SYS 약150mW. 500mA 부품 정격이 실제 PCB에서 두 레일 동시 최대 부하를 보장하지 않는다.

근거: [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3

## B7 · 양전압 10채널 측정

ADCRANGE=0: ±163.84mV, CURRENT_LSB=312.5nV/R, SHUNT_CAL=4096을 12채널에 재계산했다. 아래 표의 range는 ADC 범위이고 션트 안전 전류가 아니다.

offset ±1µV를 전류 환산하면 DIG 0.2µA, 3.01Ω 채널 0.332µA, 20Ω 0.05µA, 100Ω 0.01µA이다. LSB가 작다고 이만큼 정확한 것은 아니다. gain·션트 공차·TCR·열기전력·PCB 누설·timebase 오차를 더해야 한다.

92kΩ 대표 차동 입력 임피던스의 분류 영향은 100Ω에서 약0.1086%, 20Ω 0.0217%, 5Ω 0.00543%이다. 대표값으로 계산한 효과이며 정확도 보증 한계가 아니다.

540µs(DIG) / 4.12ms(나머지), AVG=1이다. 120Hz 한 주기에는 각각 약15.4 / 2.02 변환이 들어가며 샘플 위상과 경계를 무시한 단순 평균은 주기 편향을 만들 수 있다. charge 차분과 실제 경과시간을 사용하고 여러 VRR 주기를 포함하도록 한다.

근거: [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10

## B8 · VGL 절연 측정

R800 220Ω: 5V 기준22.73mA,113.6mW. RFM 200mA 정격의 약11.4%를 preload한다. 최소부하0 사양이지만 10% 미만에서는 일부 규격을 벗어날 수 있어 preload에 의미가 있다. 0.5W 실제 MPN/온도 정격 확인 필요.

TPS7A16 출력22µF는 2.2µF 최소 권고보다 크지만 DC bias 후 값 확인이 필요하다. RFM 무부하/경부하 출력은 정확한5V가 아니며 기동 때 전압·커패시터 정격도 확인해야 한다.

ISO1641 side1은80pF 제한을 우선 적용한다. 2.2k,80pF의 단순 상승시간은149ns. 일반 400kHz RC 한계161pF만 보고 허용하면 안 된다.

VGL1/2 션트20Ω. VGL2 100–200µA drop2–4mV. VBUS 입력의 대표1MΩ 경로는 |VGL|/1MΩ만큼 소스를 추가 부하하며 DUT 션트 전류와 구분해야 한다.

근거: [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10 · [ISO164x / SLLSFC2D](https://www.ti.com/lit/ds/symlink/iso1641.pdf) — Table 5-1, §6, §8–10 · [TPS7A16 / SBVS171F](https://www.ti.com/lit/ds/symlink/tps7a16.pdf) — pin functions, §7, §8–10 · [RECOM RFM / Rev.0/2018](https://recom-power.com/pdf/Econoline/RFM.pdf) — p.1–4

## B9 · MOSCATO 내부 PMIC

추후 필요한 인터페이스 정보: VBAT·IO·SYS 소비전류/peak, 양·음 출력 범위, enable sequence, I²C 주소·속도·전원 OFF 상태 입력 허용 조건. 현재 보고서의 전원 예산 공백과 연결된다.

근거: 현재 source contract 및 사용자 부하 조건

## B10 · 측정 테스트 포인트

고임피던스 sense/FB node의 probe capacitance·누설도 측정에 영향을 준다. test point에 별도 R/C를 임의 추가하지 않는다.

근거: 현재 source contract 및 사용자 부하 조건

## B11 · STM32G0B1 MCU

VDD/VDDA 및 VDDIO2에 각각100nF+4.7µF, VBAT100nF. VREF R1103=0Ω /100nF+1µF. 1µF는 VREFBUF 사용 시 요구되는 항목이지 현재 외부 기준 연결에 대한 독립적 필수 조건으로 오해하지 않는다.

Y1100 8MHz CL10pF에 C1107/C1108 12pF이면 series equivalent6pF이다. 목표 CL에는 약4pF stray가 필요하다는 계산일 뿐 PCB·MCU pin capacitance·crystal ESR/drive/startup을 확인한 결과는 아니다.

NRST10k×100nF≈1ms. SWD33Ω은 edge damping 후보이며 케이블·layout 의존. 64MHz/USB HSI48+CRS, I²C TIMINGR와 Fm+ 설정은 코드 빌드·파형 증거가 없어 미검증이다.

근거: [STM32G0B1 / DS13560 Rev 6](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) — LQFP48 pinout / alternate functions; Fig.15; electrical characteristics · [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10

## B12 · USB 절연 / ESD

R1202–R1205 24Ω은 ADuM application의 series termination 구성이다. R1207 100k는 attach 기본 low. 100nF와1µF는 local bypass이며 USB cable 전원과 board 전원을 임의 bridge하지 않는다.

J1200 USB4105-GF-A의 최종 제조사 footprint 치수·실장 land와 ESD pulse 성능은 별도 검증이 남아 있다. 논리적 pin net 일치만으로 USB 신호 무결성·절연 거리 합격을 주장하지 않는다.

근거: [ADuM4160 / Rev E](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf) — Pin functions; applications / power supply configurations · [TPD2EUSB30 / SLVSAC2G](https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf) — p.3 pin table; application/layout · [TPD1E10B06](https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf) — pin table; electrical/application

## B13 · MOSCATO 제어 / 1.8V I²C

TCA 내부10k와 외부2.2k의 병렬은약1.803k. passive RC 근사로1MHz rise120ns이면C≈78.6pF, 외부모드2.2k만이면≈64.4pF이다. 내부 accelerator·케이블·양쪽 sink VOL까지 포함한 확정 규격은 아니다.

두 rail의 pullup 전류가 동작에 관여하므로 저전압측1.8V/2.2k만으로 sink capability를 판단하지 않는다. 외부 장비 자체 pullup 존재·전압·저항도 합산해야 한다.

R1302 47Ω enable series, R1300/R1304 10k 기본 low, C1300/1 및 C1310/1 100nF bypass. MOSCATO 수신 핀의 전원 OFF 허용 조건은 내부 문서가 없어 미확정이다.

근거: [SN74AXC2T45 / Rev.D](https://www.ti.com/lit/ds/symlink/sn74axc2t45.pdf) — pin functions, Ioff / VCC isolation, direction table · [TCA9406 / SCPS221G](https://www.ti.com/lit/ds/symlink/tca9406.pdf) — Pin functions; electrical characteristics; application

## B14 · DUT 헤더 / 확장

10cm jumper와 DUT 내부 trace 저항·인덕턴스는 수치가 없으므로 drop/전환 overshoot에 포함하지 못했다. 평균전류 표만으로 순간 peak와 접점 스트레스를 확정할 수 없다.

DUT2.2µF의 충전은 측정 window 밖이어도 전원·션트 정격 검토 대상이다. Iinitial≈V/R은 source current limit/ESR/배선을 무시한 상한 screening이며 실측 peak가 아니다.

근거: 현재 source contract 및 사용자 부하 조건

## B15 · LED / 기구 / 보조 TP

5V green Vf=2V 예시에서3.3k는0.91mA. 3.3V green Vf=2V에서1.5k는0.87mA. 실제 LED MPN의 Vf·밝기·온도 및 MCU 구동 상태로 재확인해야 한다.

R1500–1502 저항 소비는 위 예시에서 수mW 수준이나 실제 정격은 BOM 구매품으로 확인한다. 기구홀 주변 copper clearance와 chassis 연결 정책은 PCB 항목이다.

근거: 현재 source contract 및 사용자 부하 조건

## 분압 설정 계산

0.1% 저항만의 양의 worst-case 변화와 FB bias screening을 분리했다. IC 자체 출력 정확도와 line/load/온도 조건이 별도로 남으므로 이 표를 합격 범위로 읽으면 안 된다.

| rail | Rtop_refs | Rtop_ohm | Rbottom_ref | Rbottom_ohm | nominal_V | divider_uA | resistor_0p1pct_plus_mV | LDO_100nA_bias_screen_mV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AUX | R200+R201 | 525000.0 | R202 | 100000.0 | 5.0 | 8.0 | 8.408408 | LDO 값 적용 제외 |
| VBAT | R300+R301 | 375000.0 | R302 | 100000.0 | 3.8 | 8.0 | 6.006006 | LDO 값 적용 제외 |
| CTRL | R400+R401 | 468750.0 | R402 | 150000.0 | 3.3 | 5.333333 | 5.005005 | 46.875 |
| DIG | R500 | 82500.0 | R502 | 150000.0 | 1.24 | 5.333333 | 0.880881 | 8.25 |
| VDDI | R520+R521 | 187499.0 | R522 | 150000.0 | 1.799995 | 5.333333 | 2.001991 | 18.7499 |
| VCI | R540+R541 | 412499.0 | R542 | 150000.0 | 2.999995 | 5.333333 | 4.404394 | 41.2499 |
| IO | R600 | 75000.0 | R602 | 150000.0 | 1.2 | 5.333333 | 0.800801 | 7.5 |
| SYS | R620+R621 | 187499.0 | R622 | 150000.0 | 1.799995 | 5.333333 | 2.001991 | 18.7499 |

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
- Vdrop=I×R; Pshunt=I²R; INA range=163.84mV/R; offset 환산=1µV/R. 전체 측정오차는 offset만으로 확정되지 않는다.
- Iaverage=(Qend−Qstart)/(tend−tstart). charge 레지스터 부호·LSB·overflow·일관된 read와 실제 시간 경계를 처리해야 한다. 변환 속도와 MCU read 속도는 별개이다.
- DUT capacitor 충전/방전 때문에 Iboard−IDUT의 구간 평균은 C×(Vend−Vstart)/T이다. 2.2µF, endpoint 차10mV 예시라면1초에22nA,1/120초에2.64µA이다. 이것은 실제 오차 보증값이 아니라 경계 전하 영향 예시이다. 온·오프 제외와 별개로 VRR 구간 경계가 중요하다.
- INA의 timebase·charge 정확도는 full-scale 조건과 실제 reading-relative 오차를 구분한다. 미소 전류에서 “charge±1%니까 전류도±1%”라고 해석하지 않는다.
- Fault screening: 정상 평균전류의 I²R이 작더라도 DUT capacitor 기동이나 short의 에너지가 작다고 결론낼 수 없다. 전원 current limit, pulse duration, shunt pulse curve가 필요하다.

## 최종 설계 판단 제안

현 승인 구조인 DIG5Ω/SRC, VCI·VDDI SRC, 12채널, VGL polling, 3버스 MCU 구조는 유지하면서 H01–H10을 닫는 순서를 권한다. 이번 검토만으로 특정 R/C를 새 값으로 확정하거나 입력필터를 일괄 추가하지 않는다. 우선 실제 MLCC/션트 MPN·부하/허용전압을 확정하고, FB 오차와 전원 예산을 계산한 뒤 필요한 변경만 사용자와 결정한다.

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

- [TPS2660 / SLVSDG2G](https://www.ti.com/lit/ds/symlink/tps2660.pdf) — §6, §7.5, §9.3, application/layout; [보관 PDF](../R2_DATASHEET_REVIEW_008/sources/tps2660.pdf)
- [TPS6213x / SLVSAG7F](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) — §9.2.2, Table 9-2, layout; [보관 PDF](../R2_DATASHEET_REVIEW_008/sources/tps62130a.pdf)
- [TPS7A90 / SBVS324B](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) — §5.3/5.5, §6.3.6, §7.1.1–7.1.3; [보관 PDF](../R2_DATASHEET_REVIEW_008/sources/tps7a90.pdf)
- [INA228 / SLYS021A](https://www.ti.com/lit/ds/symlink/ina228.pdf) — p.2–5, §7.3, §7.6, §8.1.4, §10; [보관 PDF](../R2_DATASHEET_REVIEW_008/sources/ina228.pdf)
- [ISO164x / SLLSFC2D](https://www.ti.com/lit/ds/symlink/iso1641.pdf) — Table 5-1, §6, §8–10; [보관 PDF](../R2_DATASHEET_REVIEW_008/sources/iso1641.pdf)
- [TPS7A16 / SBVS171F](https://www.ti.com/lit/ds/symlink/tps7a16.pdf) — pin functions, §7, §8–10; [보관 PDF](../R2_DATASHEET_REVIEW_008/sources/tps7a16.pdf)
- [RECOM RFM / Rev.0/2018](https://recom-power.com/pdf/Econoline/RFM.pdf) — p.1–4; [보관 PDF](../R2_DATASHEET_REVIEW_008/sources/rfm.pdf)
- [SN74AXC2T45 / Rev.D](https://www.ti.com/lit/ds/symlink/sn74axc2t45.pdf) — pin functions, Ioff / VCC isolation, direction table; [보관 PDF](../R2_DATASHEET_REVIEW_008/sources/sn74axc2t45.pdf)
- [TPD2EUSB30 / SLVSAC2G](https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf) — p.3 pin table; application/layout; [보관 PDF](../R2_DATASHEET_REVIEW_008/sources/tpd2eusb30.pdf)
- [TPD1E10B06](https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf) — pin table; electrical/application; [보관 PDF](../R2_DATASHEET_REVIEW_008/sources/tpd1e10b06.pdf)
- [Same Sky PJ-102AH](https://www.sameskydevices.com/product/resource/pj-102ah.pdf) — mechanical/pin drawing; [보관 PDF](../R2_DATASHEET_REVIEW_008/sources/pj102.pdf)
- [TCA9406 / SCPS221G](https://www.ti.com/lit/ds/symlink/tca9406.pdf) — Pin functions; electrical characteristics; application; [보관 PDF](sources/tca9406.pdf)
- [STM32G0B1 / DS13560 Rev 6](https://www.st.com/resource/en/datasheet/stm32g0b1cb.pdf) — LQFP48 pinout / alternate functions; Fig.15; electrical characteristics; [보관 PDF](sources/stm32g0b1.pdf)
- [ADuM4160 / Rev E](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf) — Pin functions; applications / power supply configurations; [보관 PDF](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf)
