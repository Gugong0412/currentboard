# R2-009 / Capture-012 — DUT 피드백 선택 정정

사용자 확정: **DIG·VCI는 DUT 기준**, **VDDI는 SRC 기준 유지**. R2-007/008에서 SRC로 바뀌었던 DIG·VCI의 실장 선택을 정정했습니다. 기존 원본은 보존했습니다.

|채널|실장|미실장|제어하는 넷|목표 nominal|
|---|---|---|---|---|
|DIG|R505|R506|VDDI_DIG_DUT|1.24 V|
|VCI|R545|R546|VCI_DUT|약3.0 V|
|VDDI|R526|R525|VDDI_SRC|약1.8 V|

회로의 기존 선택 점퍼를 사용하므로 원시 핀-넷 목록은 동일합니다. 실제 동작 경로는 Population/DNP를 반영해야 하므로 각 쌍의 단독 실장과 DUT/SRC→FB_SEL 경로를 별도로 검증했습니다. 두 개 모두 실장/미실장한 잘못된 경우도 검출했습니다.

## 새 검증 결과

- KiCad CLI 10.0.7로 R2-009에서 새 XML 넷리스트와 ERC 생성: **ERC 0건, 계약/BOM/펌웨어 정의 검사 8,437개 통과**.
- Capture 전체·개별 EDIF를 다시 읽어 새 XML의379개 부품·1,035핀 대조. 네 점퍼의 Value/Population/DNP/Note 외 전기적 속성 변경 없음.
- 12채널, VGL polling, 100mil 좌표, 19개 NC, 개별 핀/외부 공통 배선 유지. PWR_RTN은 라벨 전용, 접지 심볼214개 유지.
- 011과 핀·배선·라벨 좌표 동일. 원본008·Capture011 hash 보존.
- 원시 넷리스트/ERC 검증: [native/verification_summary.json](native/verification_summary.json).
- Capture 상세 검증: [VALIDATION.json](../R2_CAPTURE_DUT_012/checks/VALIDATION.json), [실장 경로](../R2_CAPTURE_DUT_012/checks/FEEDBACK_PATHS.json), [변경 목록](../R2_CAPTURE_DUT_012/checks/CHANGES.csv).

## 측정 해석 및 남은 설계 검토

DIG·VCI의 FB 하단150kΩ에 기준0.8V가 걸리므로 이상적인 분압 전류는0.8/150k = **5.333µA**입니다. 이 전류가 DUT 측 션트를 통과하므로 원시 전류에 포함됩니다. 실제값은 저항/기준전압 오차·FB 입력전류 등에 영향받습니다. 고정값 자동 차감이나 거의0인 슬립 전류의 강제0 처리는 구현하지 않았습니다. 실행 펌웨어 숫자 설정·헤더는 그대로입니다.

이상적 정상상태 예: DIG DUT1.5~3mA일 때 SRC는 약1.2701~1.3001V, VCI DUT150µA일 때 SRC는 약3.0155V가 필요합니다. 이는 분압 전류를 포함한 I×R 계산이며 실제 정확도/과도응답 보장이 아닙니다. VDDI는 공통 SRC 유지로500µA/20Ω에서 해당 DUT분기 약10mV 강하가 남습니다.

보드의 DUT 넷 기준이며 외부 케이블/커넥터 이후까지 원격센스한다는 뜻은 아닙니다. VBUS는 기존 SRC 측을 유지합니다. 측정은 전원 안정화 이후 구간이며 전원 켜기/끄기를 포함하지 않습니다.

**DUT 피드백 루프 안정성은 미검증**입니다. 실제 DUT 커패시터(VCI2.2/4.7µF 미확정), 션트 및 출력 커패시터가 포함된 루프 검토가 필요합니다. 이번 변경에서는 보상/필터 커패시터를 추정해 바꾸지 않았습니다. ERC 통과를 제작 승인으로 해석하지 않습니다.

기존 데이터시트 검토008의 DIG·VCI SRC/분압우회 설명만 이번 문서로 대체합니다. 기존 미해결사항(예: DIG raw100µA ALERT 임계값과 실제1.5~3mA 조건의 관계, I²C 실제 타이밍, PCB Kelvin 배선)은 해결됐다고 간주하지 않습니다. Capture17.2 실제 import·DSN netlist·DRC 및 제작 승인은 여전히 확인 필요/HOLD입니다.

## 파일

- [KiCad R2-009 안내](../R2_REPAIRED_009/README_R009_KO.md)
- [Capture012 사용법](../R2_CAPTURE_DUT_012/README_KO.md)
- [011/012 비교 HTML](../R2_CAPTURE_DUT_012/COMPARE.html)
- [Capture ZIP](../R2_Capture17_DUT_012.zip)
