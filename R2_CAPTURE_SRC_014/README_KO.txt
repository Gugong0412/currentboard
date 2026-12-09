# Capture014 — VCI SRC 피드백

R2_ALL_SRC_014.edf 하나를 새 Capture/Allegro Design Entry CIS17.2 프로젝트로 import합니다.
100mil(0.100inch) 배치, 기능별12페이지+ROOT1장. 이전013은 보존했습니다.

- VCI: R545 DNP / R546 FIT. SRC3.0V 설정, R547=100Ω 유지.
- DIG: R505 DNP / R506 FIT. R507=5Ω, SRC1.24V 유지. 정확한 구매 MPN 미확정.
- VDDI: R525 DNP / R526 FIT. SRC 피드백 유지.

KiCad R2_REPAIRED_011의 새 넷리스트와 대조했습니다. 379부품/1035핀/12채널/19NC/214접지심볼 유지.
100mil, 개별핀·외부 공통배선, PWR_RTN 라벨전용, 값 표시를 유지했습니다.
P05_VCI에서 R545=0R[DNP], R546=0R을 확인하세요. COMPARE.html로013/014 비교가 가능합니다.
checks/CHANGES.csv, FEEDBACK_PATHS.json 참조. MCU 문서는 ../R2_REPAIRED_011/MCU_PIN_GUIDE_KO.md입니다.
DIG와 VCI 모두 분압전류가 션트를 우회하므로 DUT 분압전류를 차감하지 않습니다. 실행 펌웨어 검증은 별도입니다.
실제 Capture17.2 import/DSN netlist/NC 속성/DRC 및 하드웨어 응답은 미검증. 기존 제작 HOLD 유지.
