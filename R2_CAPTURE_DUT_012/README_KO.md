# Capture DUT 피드백 수정본 012

R2_ALL_DUT_012.edf 하나를 **새 Capture/Allegro Design Entry CIS 17.2 프로젝트**로 import하세요. 12개 기능 페이지 + ROOT가 함께 들어갑니다. 기존011에서 확인한 설정과 0.100 inch(100 mil) 그리드를 사용하고 추가 축소를 적용하지 마세요.

|전원|실장|미실장|피드백 기준|
|---|---|---|---|
|DIG|R505|R506|VDDI_DIG_DUT, 1.24 V 목표|
|VCI|R545|R546|VCI_DUT, 약 3.0 V 목표|
|VDDI|R526|R525|VDDI_SRC, 기존 유지|

각 쌍은 하나만 실장합니다. 둘 다 실장하면 션트가 우회되고, 둘 다 미실장하면 피드백이 끊깁니다. 변경은 무전원에서만 합니다.
기준 소스는 R2_REPAIRED_009의 새 KiCad 10.0.7 XML/ERC입니다. 기존011의 검증된 도면 배치를 사용해 실장 속성과 Value 표시를 갱신했습니다. 부품 핀/배선/라벨 좌표는 동일합니다. 그래픽 NC X 19개, 개별 핀 및 외부 공통 배선, 실제 접지 심볼과 PWR_RTN 라벨 전용 표현을 유지했습니다.

COMPARE.html에서011/012를 비교하세요. checks/CHANGES.csv는 네 점퍼의 변경, FEEDBACK_PATHS.json은 실장 선택을 반영한 경로 검증, PHYSICAL_PIN_NETS.csv는 새 KiCad 대비 핀 대조표입니다.
Capture import 후 P03의 R505/R506과 P05의 R545/R546 Value/DNP, P04의 R525/R526 유지 상태를 확인하세요. Capture DSN 넷리스트/DRC는 회사 PC에서 확인이 필요합니다. 이 미리보기는 EDIF 렌더링이며 Capture 화면이 아닙니다. NC X의 실제 Is No Connect 속성 인식도 미확인입니다.

DUT 분압 전류 약5.333 µA가 DIG/VCI 션트 측정에 포함됩니다. 실행 펌웨어의 자동 차감은 구현하지 않았습니다. 보드 DUT 넷이 기준이며 외부 케이블 이후 전압까지 보장하지 않습니다. DUT 피드백 루프 안정성은 미검증입니다. 기존008 데이터시트 보고서 중 DIG·VCI SRC 피드백 설명은 이번 수정으로 대체되며, 다른 미해결 항목과 제작 HOLD는 유지합니다.
