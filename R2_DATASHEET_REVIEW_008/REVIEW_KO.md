# Capture 008 데이터시트 재대조 보고서

[GitHub에서 읽는 전체 보고서](REVIEW_KO.md) · [HTML 보고서](REVIEW.html) · [27개 항목 재대조표](RECONCILIATION.csv) · [검증 결과](VALIDATION.json)

검토 대상: `R2_CAPTURE_FINAL_008/R2_ALL_FINAL_008.edf`.
기준 회로 커밋: `06169cd3c3f62ee769500ba90c659ba8fb7ad4bb`.
EDIF SHA256: `47b9a0c0736c55587e63cbf2003dead610f9ce642d5d7cc3ef8678b59954a707`.

## 결론

008의 379개 부품 속성과 1,035개 물리 핀 연결은 005 및 native 기준과 일치합니다. 기존 27개 검토 항목의 설계 판정은 유지합니다. 그리드·심볼 변경을 설계 문제 해결로 처리하지 않았습니다. 현재 자료만으로 제작 적합성을 확정할 수 없습니다. 이번 작업에서는 회로·BOM·펌웨어를 수정하지 않았습니다.

|항목|008 재대조 결과|남은 일|
|---|---|---|
|PWR_RTN / F06|U100 6·8·17번은 PWR_RTN, 9번은 GND. PWR_RTN 전원 심볼 0개|PCB에서 두 넷을 임의로 합치지 않음|
|접지·그리드 / F27|12페이지 핀·배선 도형과 50 mil 정렬 재검사 통과. GND/GND_F/USB_GND 분리|회사 PC의 전체 Capture import, DRC, export netlist 필요|
|DIG ALERT / F01|SOVL 400, ADCRANGE 0, 20Ω → 100µA. 정상 평균 1.5–3mA보다 낮음|알람 목적과 실제 적용 펌웨어 확인 후 문턱 협의|
|측정 모드 / F13·14|12채널 모두 shunt-only continuous, AVG 1. DIG 540µs, 나머지 4120µs|VBUS 최신값/전력 표시를 가정하지 않음. 평균 구간과 실제 코드 확인|
|LDO / F03·09|실제 저항값으로 6개 분압 계산 재확인. DIG/VCI 포함 SRC feedback 유지|허용 DUT 전압, IFB·공차·배선·과도 오차 예산 확정|
|VGL / F18|두 INA의 GND_F·F_3V3 및 MCU ALERT 미연결 확인|polling 유지, 외부 계측기·케이블의 접지 단락 방지|
|RFM / F19|220Ω 부하 계산 유지. 데이터시트 최소 부하는 0%; 10% 미만에서는 일부 사양 미충족 가능|10%를 동작 자체의 필수 최소 부하로 표현하지 않음. 실제 출력/발열 조건 확인|
|구매·물리 설계 / F02·20·27|자동 추출한 FIT/PLACEHOLDER 구매품·풋프린트 미완료 239개|MPN/패드/PCB 승인, MOSCATO 사내 인터페이스 조건 필요|

## 출처 재확인 범위

보관 PDF 11종의 관련 application/핀/정격 항목을 다시 읽었습니다. TPS2660 p.26의 RTN 분리, TPS62130A Table 9-2, TPS7A90 p.5 IFB와 p.20 capacitor derating, INA228 p.5/23/28, ISO1641 bus 용량, TPS7A16 출력 capacitor, RECOM p.1 Note 3, SN74AXC2T45 Ioff, TI ESD 핀 표, PJ-102AH p.2 도면을 사용했습니다.

로컬 PDF가 없는 ADuM4160 Rev.E(p.9·12), STM32 DS9826 Rev.6, YAGEO RT V.17, Coilcraft XFL4020-222MEC는 제조사 웹 원문을 다시 확인했습니다. ADuM 핀 표 페이지 참조는 p.9로 바로잡았습니다. 정확한 구매 MPN이 미정인 수동소자와 GCT/Abracon 실물 도면 대조는 완료 처리하지 않았습니다. 출처 링크·판본·보관 PDF 해시는 [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json)에 있습니다.

## 읽는 방법과 한계

저장소 전체를 내려받아 이 폴더의 REVIEW.html을 브라우저로 여세요. 검색으로 F01, VCI, B8 등을 찾을 수 있습니다. 회로 이미지는 실제 008 렌더링을 참조합니다. GitHub 웹에서는 이 요약과 CSV를 바로 볼 수 있습니다.

정적 대조는 실제 PCB의 안정도·노이즈·기동·발열 시험을 대신하지 않습니다. KiCad ERC/Capture DRC를 이번 보고서 작업에서 새로 실행하지 않았으며, 실제 firmware 실행 코드와 MOSCATO 내부 회로도 범위 밖입니다. 변경안은 사용자와 논의 후 별도 적용합니다.

재현 순서: `python R2_DATASHEET_REVIEW_008/build_report.py`, `python R2_DATASHEET_REVIEW_008/reconcile.py`, 이후 `check_report.cjs`로 HTML 확인.


## 27개 항목 상세


### F01 · DIG ALERT 문턱과 정상 전류의 불일치

**판정:** 우선 논의 · B7 / DIG

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** firmware_definitions.json: U700, R507=20Ω, ADCRANGE=0, SOVL=400, DIAG_ALRT_CONTROL=0. 실제 ALERT는 U1100 PA0로 연결된다.

**판단:** 400×5µV/20Ω=100µA. 정상 1.5–3mA보다 낮다. 이 설정을 실제 펌웨어가 쓰면 정상 상태에서도 over-limit를 검출한다. ADC full-scale 8.192mA와 ALERT 문턱은 별개이다. 실제 실행 펌웨어의 적용 여부·차단 동작은 미확인이다.

**완료 조건:** 알람 목적(활동 검출/과전류 차단)과 정상 피크를 먼저 확정하고 문턱·지연·래치/해제 정책을 합의. 펌웨어 정의와 실행 코드의 일치 증거 필요. 이번에는 변경하지 않음.

**출처:** [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf)


### F02 · 구매 MPN 및 물리 풋프린트 미완성

**판정:** 제작 전 보류 · 전체

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** EDIF 부품 속성에 빈 Footprint와 “확인 필요” MPN이 남아 있다. U900은 MOSCATO_PLACEHOLDER. 상세 목록은 BOM 미완료 표/CSV에 포함.

**판단:** 논리 핀 검증은 패드 번호·패키지·land pattern 검증을 대신하지 않는다. 특히 2단자 실물 션트의 논리 4핀(1/3, 2/4)은 해당 pad/net-tie 구현이 필요하다.

**완료 조건:** 외주 발주 전에 구매품별 MPN–심볼 핀–실물 패드–PCB 풋프린트 대조표 확정. MOSCATO는 사용자가 사내에서 검토하고 공개 보고서에는 인터페이스 확인 결과만 전달.

**출처:** [YAGEO RT / V.17 / p.2 ordering; p.5–6 ratings/derating](https://yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L)


### F03 · LDO 큰 피드백 저항의 오차 예산

**판정:** 조건부 · B4 / B5 / B6

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** 모든 TPS7A90 하단 저항은 150kΩ. 상단은 CTRL 468.75kΩ, DIG 82.5kΩ, VDDI/SYS 187.499kΩ, VCI 412.499kΩ, IO 75kΩ.

**판단:** 분압 전류는 약5.33µA. IFB를 ±100nA로 잡는 보수적 선별 계산에서 상단 저항×IFB 만큼 전압 오차가 생긴다. VCI 약±41.25mV, CTRL 약±46.88mV. 이는 IC 정확도·저항 공차·배선 강하와 별도이며 실제 3.3V 입력에서 이 오차가 반드시 발생한다는 뜻은 아니다(데이터시트 IFB 시험조건 VIN=6.5V).

**완료 조건:** DUT 각 rail 허용 전압을 확정한 뒤 현 값 유지 가능 여부 판단. 전압 오차를 줄여야 할 때만 분압 저항 축소를 논의. 허락 없이 값 변경하지 않음.

**출처:** [TPS7A90 / SBVS324B / §5.3/5.5, §6.3.6, §7.1.1–7.1.3](https://www.ti.com/lit/ds/symlink/tps7a90.pdf)


### F04 · 명목 커패시턴스와 실제 구매품을 구분

**판정:** 조건부 · B2–B6 / B8

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** Buck 출력은 22µF×2. LDO 로컬 출력도 22µF×2. B5/B6 입력은 10µF+100nF이며 BOM에서 DC bias 포함 유효≥5µF를 요구한다. 다수 capacitor MPN 미확정.

**판단:** TPS7A90 §7.1.3는 명목 권장값에 50% derating을 반영한다고 명시한다. 따라서 입력 10µF 하나를 즉시 “미달”로 판정하지 않는다. 실제 DC bias/온도/공차 곡선과 기존 유효용량 조건 충족 여부는 미확인이다.

**완료 조건:** 입출력 전압별 유효용량 곡선과 온도·정격을 구매품으로 증빙. 션트 뒤 DUT 2.2/4.7µF는 로컬 안정화 capacitor와 분리하여 확인.

**출처:** [TPS7A90 / SBVS324B / §5.3/5.5, §6.3.6, §7.1.1–7.1.3](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) · [TPS6213x / SLVSAG7F / §9.2.2, Table 9-2, layout](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) · [TPS7A16 / SBVS171F / pin functions, §7, §8–10](https://www.ti.com/lit/ds/symlink/tps7a16.pdf)


### F05 · 입력 OVP와 후단 Buck의 과도 내압 협조

**판정:** 조건부 · B1

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** U100 TPS26600, R100=110k/R101=4.99k/R102=10k; D100=SMBJ18CA. 후단 U200/U300 TPS62130A.

**판단:** 비교기 typ 1.19V 기준 UVLO 상승 약9.922V, OVP 상승 약14.874V. 약10/15V 표기는 설계 목표 근사치다. 정상 12V 경로는 성립하나 OVP 지연 중 과도전압은 별개이며 입력 TVS만으로 후단을 17V 이하로 유지한다고 단정할 수 없다.

**완료 조건:** 사용 어댑터 최대 전압·케이블·허용 surge를 정하고 OVP 최대 문턱+지연, TVS 실물 clamp 및 후단 입력 내압을 함께 확인. 정상 12V 전용인지 사용조건도 문서화.

**출처:** [TPS2660 / SLVSDG2G / §6, §7.5, §9.3, application/layout](https://www.ti.com/lit/ds/symlink/tps2660.pdf) · [TPS6213x / SLVSAG7F / §9.2.2, Table 9-2, layout](https://www.ti.com/lit/ds/symlink/tps62130a.pdf)


### F06 · RTN·SHDN·FLT·잭 연결

**판정:** 구성 확인 · B1

**008 대조:** 연결 판단 유지; PWR_RTN 표시 혼동은 008에서 개선

**실제 구성:** 008의 RTN/EP는 PWR_RTN 배선+라벨이고 접지 심볼은 없음. GND는 별도 시스템 GND 심볼. SHDN·IMON은 NC. FLT는 10kΩ로 CTRL_3V3 pull-up. J100 1=RAW, 2=GND, 3=NC. R103=8.06kΩ로 nominal current limit 약1.49A, C101=100nF로 출력 slew 제어.

**판단:** RTN과 GND의 구분 및 SHDN default-on 의도는 TPS26600 방식과 부합한다. FLT는 MCU 논리 도메인으로 읽는다. J100 switch pin은 별도 전원 스위치 제어 신호가 아니라 잭 접점이며 미사용이다.

**완료 조건:** RTN을 PCB에서 임의 GND plane에 합치지 않음. PJ-102AH 실물 핀/실장 방향 및 전원 plug 극성은 외주 풋프린트 승인 때 재확인.

**출처:** [TPS2660 / SLVSDG2G / §6, §7.5, §9.3, application/layout](https://www.ti.com/lit/ds/symlink/tps2660.pdf) · [Same Sky PJ-102AH / mechanical/pin drawing](https://www.sameskydevices.com/product/resource/pj-102ah.pdf)


### F07 · Buck 전압·LC·소프트스타트

**판정:** 조건부 · B2 / B3

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** U200: (523k+2k)/100k→5.000V. U300: (374k+1k)/100k→3.800V. L200/L300=2.2µH XFL4020-222MEC, Cout 명목44µF, CSS=3.3nF. FSW/DEF=GND, VOS=출력.

**판단:** 분압과 VOS 연결 의도는 일치한다. LC는 Table9-2의 2.2µH/47µF 인접 조합이나 44µF를 제조사 명시값 그대로 검증 완료한 것으로 보지 않는다. 인덕터는 10% L 저하 전류3.1A로, 정격출력3A에 ripple을 더한 경우까지 무조건 여유 있다고 할 수 없다.

**완료 조건:** 실제 최대 부하·입력전압·L 최소값·f 최소값으로 peak current 산정 후 L saturation/발열 비교. 동시 기동·단락 상태와 출력 capacitor 실물 조건 포함.

**출처:** [TPS6213x / SLVSAG7F / §9.2.2, Table 9-2, layout](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) · [Coilcraft XFL4020 / XFL4020-222MEC row; manufacturer web table](https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xfl/xfl4020/)


### F08 · R305 방전 부하 및 PG 해석

**판정:** 구성 확인 · B3

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** VBAT R305=1kΩ. PG는 10kΩ CTRL_3V3 pull-up. EN_VBAT은 100kΩ pull-down.

**판단:** R305는 3.8V에서 약3.8mA,14.44mW를 소비하는 상시 부하/방전 경로이다. DUT 측정 경로 밖의 소비다. PG high는 정밀 전압 측정값이나 모든 부하 안정화 완료 보증이 아니다.

**완료 조건:** 전체 전력 예산에 3.8mA 포함. 기동/꺼짐 시 PG와 EN 상태를 펌웨어 순서표에 기록.

**출처:** [TPS6213x / SLVSAG7F / §9.2.2, Table 9-2, layout](https://www.ti.com/lit/ds/symlink/tps62130a.pdf)


### F09 · DIG·VDDI·VCI는 SRC feedback

**판정:** 구성 확인 · B5

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** R506/R526/R546 FIT; R505/R525/R545 DNP. 출력 44µF는 SRC 측. nominal DUT는 DIG 1.18–1.21V, VDDI 1.79V, VCI 2.985V(사용자 평균 부하 기준).

**판단:** 션트 이후 전압을 보상하는 remote loop가 아니라 로컬 feedback이다. 승인된 구성과 일치한다. DIG 최대 평균부하에서 nominal60mV 강하는 허용100mV 이내지만 오차·배선·피크를 더해야 한다.

**완료 조건:** 아래 오차 표로 허용범위 확인. FB jumper 양쪽 동시 실장 금지: 션트를 우회하는 경로가 생길 수 있다. 기존 remote-sense 설명이 남은 문서는 다음 문서 정리 시 갱신.

**출처:** [TPS7A90 / SBVS324B / §5.3/5.5, §6.3.6, §7.1.1–7.1.3](https://www.ti.com/lit/ds/symlink/tps7a90.pdf)


### F10 · CTRL_3V3의 합산 부하와 발열

**판정:** 조건부 · B4 / B6

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** U400: AUX5V→CTRL3V3. 이 rail은 MCU, 양전압 INA 10개, USB 절연기 board side, 다수 LDO의 입력을 함께 공급한다.

**판단:** 500mA라는 IC 출력 정격만으로 전체 전력 예산을 닫을 수 없다. 예를 들어 100mA 전달 시 (5−3.3)×0.1=0.17W, 300mA이면0.51W(자체소모 제외). MOSCATO SYS/IO 부하가 미확정이다.

**완료 조건:** 정상·동시 startup·단락별 부하표 작성, ambient와 실제 구리면적/thermal via로 온도 산정. EP 접속과 열 설계는 PCB 검토에 남김.

**출처:** [TPS7A90 / SBVS324B / §5.3/5.5, §6.3.6, §7.1.1–7.1.3](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) · [STM32F072x8/xB / DS9826 Rev.6 / pinout, supply/USB, HSE oscillator](https://www.st.com/resource/en/datasheet/stm32f072c8.pdf) · [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf) · [ADuM4160 / Rev.E / p.9 pin table; p.12 power supply/layout](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf)


### F11 · 평균 전류·션트 강하·정확도

**판정:** 조건부 · B5 / B7

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** 12개 채널의 Rshunt와 펌웨어 SHUNT_CAL/CURRENT_LSB를 대조했다. 계산표에 range, 예상 강하, offset 환산을 기재.

**판단:** 수십µA를 3.01Ω으로 측정하면 1µV offset만으로 약0.332µA 오차, 10µA 기준3.32%이다. 작은 ADC LSB가 정확도를 보증하지 않는다. near-zero는 음/양 잔여값이 나올 수 있으며 0으로 강제 보정하면 평균이 편향될 수 있다.

**완료 조건:** 채널별 허용 절대오차(nA/µA)·상대오차·온도 범위를 합의. 보정 가능성 및 zero 측정 방법 결정. averaging은 offset 제거가 아님.

**출처:** [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf) · [YAGEO RT / V.17 / p.2 ordering; p.5–6 ratings/derating](https://yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L)


### F12 · 입력 RC 필터는 현재 실장되지 않음

**판정:** 조건부 · B7 / B8

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** IN± 직렬 저항은0Ω, 차동 capacitor1nF는DNP. 공급 bypass100nF+1µF는 별도로 실장.

**판단:** 필터 미실장 자체를 datasheet 위반으로 판정하지 않는다. 다만 Buck/MOSCATO 스위칭과 aliasing 억제 효과는 미입증. 0Ω를 유지하고1nF만 실장해 원하는 RC 차단주파수를 확보했다고 할 수 없다.

**완료 조건:** 배선·노이즈 조건 및 허용 응답시간을 정한 뒤 TI §8.1.4를 기준으로 R/C 쌍을 논의. 변경 시 입력 오차·과도응답 재계산. 현재 DNP 유지.

**출처:** [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf)


### F13 · VBUS 값은 현재 측정 모드에서 갱신되지 않음

**판정:** 우선 논의 · B7 / firmware

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** 모든 채널 ADC_CONFIG 상위 MODE=0xA. DIG 0xAB28, 나머지0xABE8. 모두 shunt-only continuous, AVG=1.

**판단:** 현재 설정에서 shunt current는 측정되지만 bus voltage/temperature의 최신값을 가정하면 안 된다. POWER/ENERGY를 실제 DUT 전력으로 바로 표시하는 것도 부적절하다. 양전압 VBUS 물리 연결은 DUT가 아니라 SRC이다.

**완료 조건:** 전류 전용 운용인지 전압·전력 표시도 필요한지 합의. 전압 측정을 추가하면 변환주기가 바뀌므로 평균·알람 timing도 다시 검토.

**출처:** [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf)


### F14 · 평균 구간과 CHARGE 처리 구현은 별도 확인

**판정:** 조건부 · B7 / firmware

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** DIG shunt 변환540µs, 나머지4120µs, AVG1. 측정 구간은 전원 안정화 후부터 shutdown 전까지이며 sleep↔active는 포함.

**판단:** CHARGE 기반 평균은 (Q종료−Q시작)/실제 경과시간으로 정의할 수 있으나 실제 코드 확인은 수행하지 않았다. 서로 다른 IC/MCU 시계, read 시점, rollover 및 누락을 처리해야 한다. triggered mode의 accumulation을 이용하면 안 된다.

**완료 조건:** 구간 진입 조건과 시간기준, signed40-bit, overflow, reset/read 원자성, 새 변환 확인을 명세. 단순 100ms 대기만을 안정화 보증으로 사용하지 않음.

**출처:** [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf)


### F15 · DUT capacitor와 측정 전류의 의미

**판정:** 조건부 · B5 / B7

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** DUT VCI capacitance는2.2µF 또는4.7µF로 미확정. 로컬 SRC에는44µF가 있다.

**판단:** 션트 전류에는 DUT 소비와 션트 뒤 capacitor의 순충전 전류가 합쳐진다. 평균 오차항은 C×(V끝−V시작)/T. VCI4.7µF, ΔV10mV, T1s 예시는47nA이며 전체 오차 보증값이 아니다. sleep/active 끝점 상태가 다르면 이 항이 남는다.

**완료 조건:** 실제 DUT capacitor·전압 변화·평균 window를 확인. startup/shutdown은 평균에서 제외하되 전기적 내압/발열 검토에서는 제외하지 않음.

**출처:** [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf) · [TPS7A90 / SBVS324B / §5.3/5.5, §6.3.6, §7.1.1–7.1.3](https://www.ti.com/lit/ds/symlink/tps7a90.pdf)


### F16 · INA 입력 임피던스가 만드는 추가 측정 항

**판정:** 조건부 · B7

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** 입력 필터0Ω이며 INA 차동 입력은 이상적인 무한 임피던스가 아니다. VCI 션트는100Ω.

**판단:** datasheet typical 차동92kΩ를 단순 병렬 경로로 보면 VCI 전류 분배 차이는 약100/(92000+100)=0.1086%. 이는 typical 모델을 이용한 선별값으로 보증 한계가 아니다. VBUS가 SRC에 연결되어 VBUS 부하가 DUT 션트 이후로 직접 더해지는 구조는 피했다.

**완료 조건:** 절대 정확도 목표가0.1%급이면 이 항과 입력 bias·누설·션트 공차를 함께 포함. 필요하면 실물 보정 또는 제조사 확인을 논의.

**출처:** [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf)


### F17 · I²C pull-up과 PCB 용량

**판정:** 조건부 · B7 / B8

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** I2C1 및 I2C2 양쪽 도메인 pull-up은2.2kΩ. U830 side1=MCU, side2=floating. INA 주소는 bus1 0x40–49, bus2 0x40–41로 중복 충돌 없음.

**판단:** 3.3V/2.2k≈1.5mA pull-up 전류. RC 근사 상승시간0.8473RC는100pF에서186ns,400pF에서746ns. ISO1641 side1 용량한도80pF를 별도로 지켜야 한다. I²C1에는10개 INA가 붙어 배선 용량을 무시할 수 없다.

**완료 조건:** 실제 bus속도와 trace/핀/connector 용량, VOL/VIL 여유를 확인. ISO1641 SCL은MCU→INA 단방향이므로 향후 clock-stretching slave 추가 시 재검토.

**출처:** [ISO164x / SLLSFC2D / Table 5-1, §6, §8–10](https://www.ti.com/lit/ds/symlink/iso1641.pdf) · [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf) · [STM32F072x8/xB / DS9826 Rev.6 / pinout, supply/USB, HSE oscillator](https://www.st.com/resource/en/datasheet/stm32f072c8.pdf)


### F18 · VGL floating 기준과 polling 유지

**판정:** 구성 확인 · B8

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** NT800은GND_F=VGL_SRC. U820/U840 VS=F_3V3, GND=GND_F, IN+=SNS_DUT, IN−=SNS_SRC, VBUS=system GND. ALERT pull-up은floating 내부에만 존재.

**판단:** 음전원 rail을 local reference로 옮겨 읽는 구성이다. VGL 전류 방향과 positive shunt voltage 의도가 일치하며 VGL1/2 polling은 승인된 방식을 유지한다.

**완료 조건:** GND_F를 system/USB GND와 임의 연결하지 않음. 계측기 접지·케이블·외주 test jig도 도메인 분리. 실제 VGL 전압·과도는 공통모드/차동 범위로 별도 확인.

**출처:** [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf) · [ISO164x / SLLSFC2D / Table 5-1, §6, §8–10](https://www.ti.com/lit/ds/symlink/iso1641.pdf)


### F19 · RFM 경부하 사양·floating LDO

**판정:** 조건부 · B8

**008 대조:** 조건부 유지; 최소 부하 0%와 10% 미만 사양 제한을 구분하도록 설명 보완

**실제 구성:** RFM0505S→RAW_5V_F→TPS7A1633→F_3V3. R800220Ω, 요구정격≥0.5W. RAW/F_3V3 각각22µF+100nF.

**판단:** R800은5V에서22.73mA(정격출력200mA의11.36%),113.6mW. 4.75V 출력 가정에서도21.59mA로 nominal10% 부하 이상이다. RFM p.1의 최소 부하는0%이며 Note3는10% 미만에서 동작은 가능하지만 일부 사양을 충족하지 않을 수 있다고 설명한다. ≥0.5W 지시는 합리적이나 구매 MPN 미확정. 무부하 5V 정전압 모듈로 취급하면 안 된다.

**완료 조건:** 입력±10% 범위·부하별 출력 envelope·최대 RAW 전압에서 R800 전력과U810 발열 확인. RECOM isolation은 보드 전체 안전절연 인증을 의미하지 않음.

**출처:** [RECOM RFM / Rev.0/2018 / p.1–4](https://recom-power.com/pdf/Econoline/RFM.pdf) · [TPS7A16 / SBVS171F / pin functions, §7, §8–10](https://www.ti.com/lit/ds/symlink/tps7a16.pdf)


### F20 · MOSCATO 공개 placeholder와 고전압 rail 조건

**판정:** 제작 전 보류 · B9 / B7 / B8

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** U900 실제 application/패드/레일 설정/정격은 공개본에 없다. AVDDH/VGH/VGL 정확한 최대 전압·inrush 미확정.

**판단:** 회사 보안 범위를 존중하여 내부 설계 검토는 제외한다. 하지만 그 출력 조건 없이는3.01Ω 션트의 단락 전력과 INA 입력 과도 한계를 닫을 수 없다. 예를 들어10V를3.01Ω에 그대로 인가하는 가정은33.2W로, 정상 µA 부하와 다른 문제다.

**완료 조건:** 사내 확인자는 rail별 최대전압·current limit·startup·단락응답·접지·pinout 확인 결과만 제공. 값과 duration에 기반한 션트 energy/정격 검토 후 제작 승인.

**출처:** [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf) · [YAGEO RT / V.17 / p.2 ordering; p.5–6 ratings/derating](https://yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L)


### F21 · 션트 단락 정격은 채널별로 판단

**판정:** 조건부 · B5 / B7

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** DIG/VDDI20Ω 1W(7W코드), VCI100Ω 0.25W. SRC feedback 기준 nominal 정적단락은 DIG76.88mW, VDDI162mW, VCI90mW.

**판단:** 계산은Vsrc²/R, 이상적정전압 단일고장 조건이다. YAGEO RT2512는70°C 이후125°C까지 derating하므로85°C의1W허용치는 약0.727W. 부품 구매코드 확인과 냉각조건이 필요하며 외부 역급전/다중 단락/과도는 이 계산으로 보증하지 않는다.

**완료 조건:** 레이아웃 온도·실제 MPN·고장 지속시간을 확인. INA ALERT+MCU는 하드웨어 fast current limiter와 동일하지 않음.

**출처:** [YAGEO RT / V.17 / p.2 ordering; p.5–6 ratings/derating](https://yageogroup.com/content/datasheet/asset/file/PYU-RT_1-TO-0-01_ROHS_L) · [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf)


### F22 · RESET·EN의 전원 순서와 역급전

**판정:** 조건부 · B6 / B13 / B14

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** U1300 VCCA=CTRL3V3, VCCB=SYS1V8, DIR=CTRL3V3. 출력47Ω 및10kΩ pull-down, 입력10kΩ pull-down.

**판단:** A→B 논리 방향과3.3↔1.8V 도메인은 일치한다. 그러나 translator 두 전원이 살아 있고 DUT 일부 rail만 꺼진 경우, 수신 pin의 보호 diode 역급전 가능성은 translator Ioff 기능만으로 닫히지 않는다.

**완료 조건:** DUT RESET/EN input absmax와 rail-off 허용조건, SYS/DIG/IO 순서 확정. MCU reset 및 USB-only 상태도 포함. 회로 변경안은 이후 합의.

**출처:** [SN74AXC2T45 / Rev.D / pin functions, Ioff / VCC isolation, direction table](https://www.ti.com/lit/ds/symlink/sn74axc2t45.pdf) · [STM32F072x8/xB / DS9826 Rev.6 / pinout, supply/USB, HSE oscillator](https://www.st.com/resource/en/datasheet/stm32f072c8.pdf)


### F23 · MCU 전원·발진·USB clock

**판정:** 조건부 · B11

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** U1100 VDD/VDDIO2/VBAT=CTRL3V3, VDDA는0Ω feed 및1µF+100nF. Y1100 ABM3B8MHz CL10pF, 양쪽12pF, 직렬0Ω. NRST10k+100nF, BOOT0 10k pull-down.

**판단:** 전원/기본 reset 구성은 의도와 일치한다. crystal load는12pF 직렬=6pF+기생용량이며 CL10pF에는약4pF 기생을 가정한다. 보드가 없으므로 실제 load·ESR/drive·기동여유 및USB48MHz clock 설정은 미검증.

**완료 조건:** Abracon 제조사 원문과 STM32 oscillator 설계 조건을 실제 crystal code로 대조하고 PCB 기생 추정·clock tree 명세 확보. 외주에 crystal 근접/return/배선 지침 전달.

**출처:** [STM32F072x8/xB / DS9826 Rev.6 / pinout, supply/USB, HSE oscillator](https://www.st.com/resource/en/datasheet/stm32f072c8.pdf)


### F24 · ADuM4160의 3.3V bypass와 USB FS

**판정:** 구성 확인 · B12

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** U1200 VBUS1=USB5V, VDD1=bypass rail; VBUS2와VDD2는CTRL3V3. SPU/SPD high, PIN=USB_ATTACH_3V3(100k pull-down). 신호 양측24Ω.

**판단:** VBUS2/VDD2를3.3V에 함께 연결하는 방식은ADI p.9/12의 regulator bypass 방식으로 타당하다. 12Mbps full-speed 용도이며480Mbps high-speed용이 아니다. default PIN low 의도도 타당하다.

**완료 조건:** MCU USB attach 시점과 disconnect/reset 처리, 양측 전원독립 조건, 실제 Capture pin mapping·PCB차동배선은 최종 확인 필요.

**출처:** [ADuM4160 / Rev.E / p.9 pin table; p.12 power supply/layout](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf) · [STM32F072x8/xB / DS9826 Rev.6 / pinout, supply/USB, HSE oscillator](https://www.st.com/resource/en/datasheet/stm32f072c8.pdf)


### F25 · USB connector·ESD·GND 분리

**판정:** 조건부 · B12

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** J1200USB4105-GF-A: CC1/2 각5.1kΩ, A6/B6 DP 공통, A7/B7 DM 공통. U1201 TPD2EUSB30 pin1/2=data, pin3=USB_GND. Shield는0Ω로USB_GND.

**판단:** 논리 신호/ESD pin 연결은 부합한다. USB_GND와system GND의 의도적 절연을 유지해야 한다. connector footprint 이름이 채워져 있어도 최신 GCT drawing/실물/패드 대조가 완료된 것은 아니다.

**완료 조건:** USB4105 실제발주 suffix와 stake/홀치수, pin번호를 승인. ESD는 connector 근접과 짧은return 경로가 중요하며 부품ESD정격을 완제품 인증으로 확대하지 않음.

**출처:** [TPD2EUSB30 / SLVSAC2G / p.3 pin table; application/layout](https://www.ti.com/lit/ds/symlink/tpd2eusb30.pdf) · [TPD1E10B06 / pin table; electrical/application](https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf) · [ADuM4160 / Rev.E / p.9 pin table; p.12 power supply/layout](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf)


### F26 · DUT connector·test point·LED의 제조 인계

**판정:** 조건부 · B10 / B14 / B15

**008 대조:** 기존 판단 유지 — 전기적 변경 없음

**실제 구성:** 12채널 DUT 출력과SRC/SNS test point가 유지된다. P12는 connector 및test point75개 부품. PWR_FLAG는KiCad ERC용 가상전원 표식으로 실장부품 아님.

**판단:** test point 존재만으로 검사 가능성이 확보되지 않는다. 실물 connector 방향·mating harness·DUT pinout과 신호별 최대전압이 필요하다. probe로 floating GND를 단락하면 회로 조건이 달라진다.

**완료 조건:** 외주에서 net별 연속성/단락 검사와 전원 off 저항 측정 결과를 제공하도록 항목화. LED는부품 Vf/정격/극성을 구매MPN 기준으로 확인. DUT 회사자료 없이는 최종승인 보류.

**출처:** [STM32F072x8/xB / DS9826 Rev.6 / pinout, supply/USB, HSE oscillator](https://www.st.com/resource/en/datasheet/stm32f072c8.pdf)


### F27 · PCB layout 검토 및 최종 Capture DRC 증거

**판정:** 제작 전 보류 · 전체 / PCB

**008 대조:** 정적 그리드/도형 재검증 통과; Capture DRC/PCB 확인은 미완료

**실제 구성:** 이번 검토는Capture008 EDIF와native netlist/속성 기준. 12페이지 drawn-wire 및50mil 정렬을 다시 검사했지만 실제008 Capture DSN 재export/DRC와 제작 PCB는 입력자료에없다.

**판단:** Kelvin pickup, switching loop, ground domains, feedback return, exposed pad, creepage, USB differential routing는논리넷리스트만으로합격시킬수없다. 문서검토를완료해도동작을100%보증하지않는다.

**완료 조건:** 외주 layout 제출 후 Gerber 전 단계에 schematic/netlist 대조와 중요배선 review를계약범위에포함. 시제품측정이어려우면최소제조검사성적서와독립설계검토확보.

**출처:** [TPS6213x / SLVSAG7F / §9.2.2, Table 9-2, layout](https://www.ti.com/lit/ds/symlink/tps62130a.pdf) · [TPS7A90 / SBVS324B / §5.3/5.5, §6.3.6, §7.1.1–7.1.3](https://www.ti.com/lit/ds/symlink/tps7a90.pdf) · [INA228 / SLYS021A / p.2–5, §7.3, §7.6, §8.1.4, §10](https://www.ti.com/lit/ds/symlink/ina228.pdf) · [ISO164x / SLLSFC2D / Table 5-1, §6, §8–10](https://www.ti.com/lit/ds/symlink/iso1641.pdf) · [ADuM4160 / Rev.E / p.9 pin table; p.12 power supply/layout](https://www.analog.com/media/en/technical-documentation/data-sheets/ADuM4160.pdf)


## 계산 및 핀 근거

[12채널 계산](CHANNEL_CALCULATIONS.csv) · [LDO 오차 계산](LDO_ERROR_SCREEN.csv) · [실제 저항값 재검사](CALCULATION_INPUT_RECHECK.csv) · [1,035핀 연결](PIN_EVIDENCE.csv) · [BOM 미완료](BOM_OPEN_ITEMS.csv)
