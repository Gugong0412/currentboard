INPUT_AUX 그리드 테스트 006 — B1+B2만 포함

1. ZIP을 별도 폴더에 풀고 INPUT_AUX_GRID_006.edf를 Capture 17.2의 기존 EDIF import 절차로 새 프로젝트에 가져옵니다.
2. 기존 005 프로젝트/cache를 덮어쓰지 마세요. VCI 및 나머지 11페이지는 변경하지 않았습니다.
3. 1 EDIF unit=1 mil이며 pin/placement/wire 기준을 50 mil(0.050 inch)로 통일했습니다. Import 설정에 최소 pin-to-pin spacing을 묻는 경우 0.050 inch를 사용합니다. 페이지 배선의 snap-to-grid를 켜고 50 mil 배선 그리드로 확인하세요. 표시 격자와 실제 배선 snap은 구분합니다.
4. U100/U200, J100, 저항/커패시터 핀에서 새 wire를 시작하고 끝내 보세요. 부품을 먼저 옮기지 않아도 붙는지 확인합니다. 테스트 배선은 확인 후 undo합니다. 필요하면 테스트 복사본에서 기존 짧은 wire 하나를 지우고 같은 두 핀을 재연결합니다.
5. 겉으로 닿는지만 보지 말고 net highlighting, DRC 및 export netlist에서 핀 연결을 확인하세요. DRC 전체 0은 보장하지 않습니다(미사용 핀 등 별도).
6. 확인할 대표 연결: J100.1→U100.1/2(VIN_12V_RAW), U100.15/16→U200.10/11/12(VIN_12V_PROT), U200.1/2/3→L200 입력(SW), L200 출력→AUX_5V, U200.5→분압 FB. PWR_RTN과 GND는 서로 다른 넷입니다.
7. 문제가 남으면 해당 Ref/pin, Import 경고 원문, 설정한 배선 그리드를 알려주세요. 회사 자료는 필요하지 않고 이 테스트 회로 부분만 있으면 됩니다. 가능하면 Capture에서 이 테스트 페이지의 netlist를 export하여 비교합니다.

변경: 심볼 핀 위치, 배치 위치, 배선 점, label anchor를 동일 그리드에 정렬. 좌표축 순서를 보존하고 다른 좌표는 합치지 않음. 전기적 net membership, Value, MPN, DNP, port 정의 그대로 유지.
검증: 실제 출력 EDIF 재파싱 후 원본 81핀 net 비교, pin/placement/wire grid 검사, 도형 연결/단락 검사, 음성 대조(의도적 단선/단락 검출).
한계: 실제 Capture 17.2 import·편집·DSN netlist는 회사 PC 확인 전입니다. AFTER.svg/png는 자체 EDIF 렌더링입니다.
