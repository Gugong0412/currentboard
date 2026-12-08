R2 전체 회로도 → Capture 17.2 변환 001 사용법
============================================

1. 시작
ZIP 전체를 C:\Temp\R2_Capture_All_001 같은 새 영문 경로에 압축 해제합니다.
COMPARE.html을 브라우저로 열면 원본과 변환 EDIF 미리보기를 좌우로 비교할 수 있습니다.
페이지 선택, 이전/다음, 확대, 각각 크게 보기, 핀 연결표 링크를 제공합니다.
인터넷 연결이나 별도 서버가 필요하지 않습니다. 폴더 구조를 유지해 주세요.

2. Capture 가져오기
- 우선 새 B5_VCI부터 확인합니다. 기존 B5 시험본의 출력/캐시 폴더와 분리합니다.
- File → Import Design → EDIF. 설치본에 따라 File → Import에 있을 수 있습니다.
- 입력: edif/B5_VCI.edf.
- Configuration: 회사 PC에 설치된 Capture 17.2의 EDIF2CAP.CFG.
- 출력: 새 빈 폴더. 기존 심볼을 재사용하지 않도록 합니다.
- 가져온 페이지를 열어 전체 화면 보기로 확인하고 별도 DSN으로 저장합니다.
- 나머지 edif/*.edf도 각각 같은 절차로 가져옵니다.

3. 전체 범위
회로 35장 + 최상위 구성도 1장, EDIF 총 36개입니다.
각 파일은 독립 디자인입니다. Lite 제한 때문에 전체 통합 DSN으로 만들지 않았습니다.
페이지당 최대 35부품/42연결넷으로 제한 이내입니다.
최상위 DDI_Phase2_2_R2.edf는 페이지 구성도 그림입니다.
다른 페이지를 자동 연결하는 계층 회로로 사용하지 않습니다.
별도 디자인 사이에는 실제 전기 연결이 없으며 CROSS_SHEET_NETS.csv로 대응을 봅니다.

4. 표시 수정 내용
- 일반 저항·0옴 점퍼·션트 127개를 지그재그로 변경.
- 4핀 Kelvin 션트의 FORCE/SENSE 핀 번호와 좌표·연결 유지.
- INS 이름을 표시하던 정의 대신 designator(참조번호)를 표시하도록 수정.
- Value를 심볼 기본 속성에도 정의해 표시 정의가 실제 속성을 참조하도록 보완.
- 원본 배치와 회전은 유지. 넷 이름 표시를 배선 위로 조금 이동.

실제 Capture 표시 결과는 아직 확인 전입니다.
새 폴더에서 가져왔는데도 Value가 안 보이면 Edit Properties → Pivot에서
Value/Part Reference의 값과 Display 상태를 확인하고, 화면·로그를 알려주세요.
수작업으로 부품 값이나 참조번호를 새로 입력할 필요는 없습니다.

5. 우선 비교할 것
B5_VCI: U540=TPS7A9001DSKR, R545=0R [DNP], R546=0R/FIT,
R547=100R(논리 4핀 Kelvin), C546=100p [DNP].
전체: 원본/변환 심볼 수, 핀 번호, 전선 접속, 같은 이름의 넷, DNP/FIT.
checks/<페이지>_pins.csv에 페이지별 기대 연결이 있습니다.
가능하면 Capture Tools → Create Netlist → EDIF 2 0 0에서 넷리스트를 내보내
가져오기 로그와 함께 전달해 주세요. CSV와 핀 단위로 재대조할 수 있습니다.

6. 참고 자료의 의미
reference/kicad/: KiCad가 원본에서 직접 출력한 SVG 36장.
reference/converted/: 생성 EDIF에서 다시 그린 SVG 36장. Capture 캡처가 아닙니다.
checks/ALL_PIN_NETS.csv: 1,035개 핀과 원래/변환 넷 이름.
checks/ALL_PART_PROPERTIES_UTF8.csv: 379개 소자의 값·실장·한글 메모 등.
checks/CROSS_SHEET_NETS.csv: 원본의 페이지 간 연결 대응.
checks/VALIDATION.json: 로컬 EDIF 검증 결과.
evidence/native/: 새 KiCad 넷리스트와 ERC, 원본 계약 대조 결과.

7. 보존 및 한계
원본 R2-008 파일을 변경하지 않았습니다. 12채널과 VGL polling을 유지했습니다.
MOSCATO는 기존 공개 자리표시자만 포함합니다.
PWR_FLAG 9개는 비교용 그래픽입니다. Capture 전원 선언은 아닙니다.
NC 19핀은 전기적으로 연결하지 않고 NC 표시했습니다. Capture DRC 예외는 별도입니다.
DNP 속성은 Capture BOM 제외 설정을 자동 적용한 것이 아닙니다.
CIS DB, PCB footprint, 시뮬레이션 모델은 매핑하지 않았습니다.
로컬 넷의 계층 접두사는 단일 페이지 표시에서 제거했습니다. 원래 경로는 CSV에 있습니다.
여러 페이지를 수동 병합하려면 넷 범위·라이선스·전원 선언을 별도로 검증해야 합니다.

8. 확인 결과
새 KiCad 기준 검증 8,437항목 통과 / ERC 0건.
EDIF의 379개 소자, 1,035개 핀, 값·DNP·핀 좌표를 새 넷리스트/원본과 대조 통과.
원본 66개 파일의 해시 유지. 실제 Capture에서의 가져오기/DRC 통과를 뜻하지 않습니다.
PACKAGE_SHA256.json은 ZIP 내부 파일들의 해시 목록입니다.
