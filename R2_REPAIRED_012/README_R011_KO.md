# R2-011 — VCI SRC 피드백

현재 기준은 이 문서입니다. 복사된 README_R009/R010 및 이전 상태 문서는 변경 이력입니다.
VCI: R545 DNP / R546 FIT, SRC 3.0V 설정. R547=100Ω 유지. DUT150µA에서 션트 강하15mV이며 배선/LDO 오차는 별도입니다.
DIG: R507=5Ω, R505 DNP / R506 FIT, SRC1.24V 유지. VDDI도 SRC 유지.
VCI 분압전류는 이제 션트를 우회하므로 DUT 측정값에서 분압전류를 빼지 않습니다. 환산계수·레지스터 숫자는 유지하며 실행 펌웨어 수정/검증은 별도입니다.
12채널, 배선, 커패시터, MCU 핀 배정은 변경하지 않았습니다. MCU_PIN_GUIDE_KO.md와 MCU_PIN_MAP.csv 참조.
새 검증은 ../R2_FIX_REPORTS_011/native, Capture는 ../R2_CAPTURE_SRC_014, SVG는 svg 폴더입니다.
R507 구매 MPN/풋프린트 적합성 미확정 및 기존 제작 HOLD 유지. ERC 통과는 실제 과도응답·정확도·하드웨어 검증이 아닙니다.
