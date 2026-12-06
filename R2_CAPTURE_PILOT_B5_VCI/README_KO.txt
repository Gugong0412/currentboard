B5_VCI / KiCad R2-008 → OrCAD Capture 17.2 시험 가져오기
=======================================================

1. 먼저 읽기
이 파일은 도형·배치·핀·전선·넷 정보를 포함한 EDIF 2.0.0 회로도입니다.
Capture의 네이티브 .DSN 파일은 아닙니다. 아래 Import 작업으로 변환합니다.
로컬에서 Capture 실행/가져오기는 아직 검증하지 못했습니다.
15개 소자 / 12개 넷 / 41개 핀 / 1페이지로, Lite의 부품·넷 개수 제한 이내입니다.
사용 중인 설치본에서 EDIF 변환기가 제공되는지는 회사 PC에서 확인해야 합니다.

2. 가져오기
① ZIP 전체를 C:\Temp\B5_VCI_Pilot 같은 영문 경로에 압축 해제합니다.
② Capture 17.2를 실행합니다. 기존 업무 프로젝트와 별도로 진행합니다.
③ File → Import Design... → EDIF 탭을 선택합니다.
   설치본에 따라 File → Import 아래에 EDIF가 있을 수 있습니다.
④ Open/Input 항목에서 B5_VCI.edf를 선택합니다.
⑤ Configuration file 항목은 Capture 17.2에 설치된 EDIF2CAP.CFG를 선택합니다.
   기본 경로가 채워져 있으면 우선 그대로 사용합니다.
   비어 있으면 회사 설치 경로에서 EDIF2CAP.CFG를 검색합니다.
   다른 버전이나 부품 다운로드용 설정 파일로 임의 대체하지 마세요.
⑥ 출력 폴더는 압축 해제한 폴더 아래의 새 capture_output 폴더로 지정합니다.
   폴더 선택 옵션이 없다면 생성 결과와 변환 로그의 위치를 확인합니다.
⑦ Import/OK를 실행하고, 생성된 디자인에서 B5_VCI / PAGE1을 엽니다.
⑧ 전체 화면 보기(Zoom All/Fit)를 실행한 후 별도 .DSN으로 저장합니다.
   .OPJ가 별도로 생성되지 않아도 먼저 디자인의 페이지를 확인합니다.

EDIF 메뉴·변환기가 없거나 CFG를 찾을 수 없다면 임의로 파일 확장자를 바꾸지 말고
해당 화면이나 오류 문구를 알려주세요. 생성된 변환 로그도 함께 보관해 주세요.

3. 반드시 비교할 내용
- reference/B5_VCI.svg: KiCad에서 직접 내보낸 원본 비교 그림. 브라우저로 열 수 있습니다.
- PIN_NET_CHECK.csv: 41개 핀의 기대 연결. Excel로 열어 Capture와 비교합니다.
- PART_PROPERTIES_UTF8.csv: 원본 값·실장 여부·MPN·풋프린트·한국어 메모.
- R545: 0R [DNP], Population=DNP / R546: 0R, Population=FIT.
- C546: 100p [DNP], Population=DNP. 미실장 소자도 회로도와 구조 넷리스트에는 남습니다.
- U540: TPS7A9001DSKR. 9·10번 CTRL_3V3, 1·2번 VCI_SRC,
  3번 VCI_FB, 4·6·11번 GND, 5번 PG_VCI, 7번 EN_VCI, 8번 VCI_NR_SS.
- R547: 100R. 1번 VCI_SRC, 2번 VCI_DUT,
  3번 VCI_SNS_SRC, 4번 VCI_SNS_DUT. 논리적 4핀 Kelvin 표현을 보존했습니다.
- R540 412k / R541 499R / R542 150k / C545 100n 값도 확인합니다.
- Reference와 Value가 보이는지, 이름이 같은 라벨끼리 실제 넷으로 연결되는지 확인합니다.

가능하면 Capture에서 Tools → Create Netlist의 EDIF 2 0 0 형식으로 넷리스트를
별도 출력해 전달해 주세요. 현재 파일과 핀 단위로 대조할 수 있습니다.
회로도 가져오기용 EDIF와 넷리스트 출력용 EDIF는 목적이 다릅니다.
페이지 화면, 가져오기 로그, 출력 넷리스트가 있으면 변환 결과를 판단하기 좋습니다.

4. 이번 시험 변환의 범위
- B5_VCI 한 장만 포함합니다. INA228은 B7_VCI이므로 포함되지 않습니다.
- 원본 회로 수정 없이 R2-008의 좌표와 배선 도형을 옮겼습니다.
- 단일 페이지 시험용이므로 /B5_VCI/VCI_FB 같은 로컬 넷 경로는 VCI_FB로 표시합니다.
  원래 전체 경로와 변환 이름의 대응은 PIN_NET_CHECK.csv에 기록했습니다.
- 원본 DNP를 Value 표시 및 Population/DNP 속성으로 전달했습니다.
  Capture의 BOM 제외/variant 설정이 자동 구성된 것은 아닙니다.
- 원본 풋프린트 이름은 SourceFootprint 속성으로 보존했습니다.
  회사 Allegro PCB Footprint 및 CIS 데이터베이스와 연결된 것은 아닙니다.
- EDIF 호환성을 위해 한글 속성은 UTF-8 CSV에 원문 그대로 보존했습니다.
- KiCad 핀 종류는 KiCadPinType 속성에 보존하고 EDIF INPUT/OUTPUT/INOUT으로 대응했습니다.
  Capture의 전원·open collector·passive ERC 분류는 별도 확인이 필요합니다.
- PCB용 Kelvin 패드 및 물리 풋프린트 미확정 사항, 하드웨어 검증 상태는 그대로입니다.
- Capture에서 검증 전이므로 제조/회사 라이브러리의 확정본으로 사용하지 않습니다.

5. 로컬 확인 결과
VALIDATION.json 참조. 새 KiCad 넷리스트와 원본 도면 연결, 승인된 계약,
EDIF를 다시 읽은 핀 연결, 값, FIT/DNP를 비교했습니다.
원본 R2_REPAIRED_008 파일들은 변환 전후 해시가 동일합니다.
이는 Capture import 성공이나 Capture에서의 ERC 통과를 의미하지 않습니다.

참고: Capture EDIF 가져오기 절차
https://support.snapmagic.com/en/articles/2651515-how-to-import-into-orcad
