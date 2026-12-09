# R2-010 / Capture013 — DIG 5Ω + SRC 피드백

## 변경 범위

사용자 요청에 따라 DIG만 변경했습니다. 원본009/012는 보존했습니다.

|항목|009/012|010/013|
|---|---|---|
|R507|20Ω|5Ω|
|R505 DUT 점퍼|FIT|DNP|
|R506 SRC 점퍼|DNP|FIT|
|DIG 설정 기준|DUT1.24V|SRC1.24V|
|VCI|DUT 피드백|유지|
|VDDI|SRC 피드백|유지|

커패시터값·배선·12채널·VGL polling·MOSCATO placeholder 유지. AC 보상/방전 부하는 추가하지 않았습니다. DIG3mA에서 션트 강하15mV,1.5mA에서7.5mV이며 LDO/배선오차는 별도입니다. 전환포함±10mV를 보장하는 수정이 아닙니다.

## 펌웨어 정의 동기화

- U700 R_ohm=5, CURRENT_LSB=6.25e-8 A/count(62.5nA), SHUNT_CAL=4096(0x1000), ADCRANGE0 유지.
- 13107.2×10^6×CURRENT_LSB×Rshunt=4096. 예시1mA에서는5mV, current register16000×62.5nA=1mA.
- 전체scale는32.768mA. ADC설정540µs/AVG1은 유지.
- 기존잠정100µA ALERT 기준을 유지하도록 SOVL400→100(0x0190→0x0064). 100×5µV/5Ω=100µA. 새 보호전류를 임의선정하지 않았습니다. 정상동작보다 낮은 기존기준의 용도는 여전히 검토필요.
- JSON/C헤더가 일치합니다. 실행펌웨어를 빌드하거나 MCU에 기록한 것은 아닙니다.
- DIG분압전류는 SRC에서 소비하므로5.333µA 차감금지. VCI의 기존DUT분압전류는 유지.

## R507 구매품 미확정

기존 RT2512BKD7W20RL은20Ω 부품이므로 제거했습니다. 새 MPN 필드는 **TBD-5R-2512-0.1PCT-1W**로 명시했습니다. 이는 발주번호가 아니라 미확정 표시입니다. 선정목표는5Ω/0.1%/25ppm/°C 이하/1W 이상입니다. 기존2512의2단자+논리4핀 Kelvin 분리패드 footprint는 보존했으며 최종MPN 치수·단자 대조 전 구매/PCB제작 승인하지 않습니다.

검색에서 정확히5Ω인 2512계열의 예는 확인했으나, 확인된 VPG J-lead0.25W는기존풋프린트/정격과 다르고, CSRT2512FT5R00은3W이나1%/50ppm으로목표정밀도와 다릅니다. PZFR2512는0.75W 범위입니다. 이들을동등품으로임의확정하거나5.1Ω을사용하지 않았습니다.

- [5Ω/1%/3W CSRT 예](https://www.digikey.ca/en/products/filter/chip-resistor-surface-mount/52?s=N4IgTCBcDaIMYGcBOAXMBWAjBAugGhHSlAAcpMCSzJMAGWgXwaA)
- [PZFR 제조사 자료](https://www.resistor.today/upload/soft/datasheet/PZFR.pdf)

정상3mA 발열은45µW. SRC가1.24V로유지되는DUT단락은약0.308W(약248mA)이므로 실제주변온도/저항derating 검토가필요합니다. 고장으로3.3V가션트에걸리면약2.178W로1W목표를초과합니다. 정상SRC제어와pass소자고장/역급전조건을혼동하지 않습니다. 이전20Ω정격검토의결론을재사용하지 않습니다.

## 검증

- KiCad10.0.7의새XML/ERC: **8,437항목통과, ERC0건**. 원본009 hash유지.
- 새XML과Capture전체/개별파일대조:379부품·1,035핀·12채널. 실장경로DIG SRC/VCI DUT/VDDI SRC검증.
- 바뀐부품은R505/R506/R507뿐. R507의20Ω MPN제거및TBD표시포함.
- 100mil 핀/배선/라벨/계층포트,19NC,214접지심볼,PWR_RTN라벨전용,개별핀/외부공통배선유지.
- 012→013 기하좌표변경없음. 실장점퍼둘다FIT/둘다DNP인경우검출.
- Capture17.2 실제import/DSN netlist/DRC는미실행. NC의실제Is No Connect속성인식도미확인.
- 수치검증은회로동작/온도/실제PCB정확도검증이아닙니다. R507구매품과전원/보호검증을포함해 제작HOLD.

## 파일

- [KiCad 프로젝트 안내](../R2_REPAIRED_010/README_R010_KO.md)
- [Capture013 사용법](../R2_CAPTURE_SRC5_013/README_KO.md)
- [새 KiCad 검증](native/verification_summary.json)
- [Capture 검증](../R2_CAPTURE_SRC5_013/checks/VALIDATION.json)
- [012/013 비교](../R2_CAPTURE_SRC5_013/COMPARE.html)
- [Capture ZIP](../R2_Capture17_SRC5_013.zip)
- [KiCad ZIP](../R2_KiCad_SRC5_010.zip)
