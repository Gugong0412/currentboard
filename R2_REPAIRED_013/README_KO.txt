R013 · KiCad 10.0.7 · 설계 검토용
DDI_Phase2_2_R2.kicad_pro를 열고 같은 이름의 루트 회로도를 선택하세요.
루트 아래쪽 PCB_GUIDE(38번)를 더블클릭하면 무축척 부품면 배치도와 메모가 열립니다. 그림은 편집 가능한 그래픽이며 전기 부품이 아닙니다. 한글은 맑은 고딕을 사용합니다.
PCB_DRAWING_GUIDE_KO.html에 실장표, 배치·배선 지침, Kelvin 연결도, 12채널 입력 극성과 업체 검토 항목이 있습니다.

R012 대비 B04~B06 분압 저항 16개 변경. 하단 각 10 kΩ, 0.1%, 25 ppm/°C 이하.
명목 출력 CTRL 3.300 V, DIG 1.248 V, VDDI 1.81008 V, VCI 3.01496 V, IO 1.200 V, SYS 1.800 V.
전압은 SRC 기준 계산값입니다. DUT 부하와 LDO 오차는 별도입니다. VDDI는 LPDP·OSC 공통 공급입니다.
R506·526·546 실장, R505·525·545 미실장. R012의 VDDI 시트 안내 오류를 바로잡았습니다.
전기 연결과 펌웨어 정의는 R012와 동일합니다. Capture015는 변경 전 자료입니다.

최종 검증은 ../R2_FIX_REPORTS_013/native_configured/verification_summary.json 및 ../R2_FIX_REPORTS_013/CHECKS_R013.json을 참조하세요.
native 폴더는 기본 라이브러리 목록이 누락된 최초 실행 기록입니다. KiCad 기본 풋프린트 라이브러리를 설치해 사용하세요.
실제 PCB, 제조사 부품 선정, MOSCATO 실물 설계와 하드웨어 검증은 미완료입니다.

배치도 추가 후 검증 결과는 ../R2_FIX_REPORTS_013/native_with_guide/ 폴더를 참조하세요.
