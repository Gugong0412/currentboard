# B5_VCI — Capture 17.2 시험 가져오기

KiCad R2-008의 B5_VCI 한 장을 도형·배선 포함 EDIF 2.0.0으로 변환한 시험본입니다. **Capture에서 실제 가져오기는 아직 검증 전입니다.** 원본 회로 및 R545 DNP / R546 FIT 설정을 유지했습니다.

## 다운로드

- [회사 PC로 가져갈 ZIP](../B5_VCI_Capture17_2_Pilot.zip) — GitHub 파일 화면에서 **Download raw file**로 다운로드
- [상세 사용법](README_KO.txt)
- [변환 EDIF](B5_VCI.edf)
- [원본 비교용 회로도 SVG](reference/B5_VCI.svg)
- [핀별 연결표](PIN_NET_CHECK.csv)
- [소자 값·실장 여부·한국어 속성](PART_PROPERTIES_UTF8.csv)
- [로컬 검증 결과](VALIDATION.json)

## Capture에서 열기

1. ZIP을 `C:\Temp\B5_VCI_Pilot` 같은 영문 경로에 압축 해제합니다.
2. Capture 17.2에서 **File → Import Design → EDIF**를 선택합니다. 설치본에 따라 File → Import 아래에 있을 수 있습니다.
3. 입력 파일로 `B5_VCI.edf`를 선택합니다. `.DSN`으로 확장자를 바꾸거나 일반 Open으로 열지 않습니다.
4. Configuration에는 **회사 PC의 Capture 17.2에 설치된 `EDIF2CAP.CFG`**를 사용합니다. 기본 경로가 있으면 먼저 그대로 사용합니다.
5. 새 출력 폴더로 가져온 뒤, 생성된 디자인의 `B5_VCI / PAGE1`을 열고 전체 화면 보기로 확인합니다.
6. 별도 `.DSN`으로 저장하고 아래 항목을 비교합니다.

EDIF 메뉴나 CFG가 없으면 해당 화면과 오류 문구를 기록해 주세요. 가져오기 로그도 보관합니다.

## 확인할 내용

- 1페이지, **15개 소자 / 12개 넷 / 41개 핀**. Lite 부품·넷 개수 제한 이내입니다.
- `R545 = 0R [DNP]`, `R546 = 0R / FIT`, `C546 = 100p [DNP]`.
- U540의 핀 번호·이름과 41개 핀 연결이 `PIN_NET_CHECK.csv`와 일치하는지 확인합니다.
- 같은 이름의 라벨이 실제로 같은 넷에 연결되는지, 소자 Reference와 Value가 표시되는지 확인합니다.
- 가능하면 **Tools → Create Netlist → EDIF 2 0 0**에서 별도 넷리스트를 내보내 주세요. 가져온 페이지 화면·변환 로그·출력 넷리스트를 함께 대조할 수 있습니다.

## 검증 범위

새 KiCad 넷리스트, 승인된 연결 계약, 원본 도면의 핀·라벨 연결, 다시 읽은 EDIF의 핀 연결 및 Value/FIT/DNP를 대조했습니다. 원본 파일 해시도 유지되었습니다. 이는 Capture 가져오기 성공이나 Capture ERC 통과를 의미하지 않습니다.

이번 파일은 B5_VCI만 포함하며 INA228이 있는 B7_VCI는 포함하지 않습니다. 단일 페이지이므로 로컬 넷의 계층 경로는 제거하고 대응표에 기록했습니다. CIS 데이터베이스·회사 PCB 풋프린트·시뮬레이션 모델은 연결하지 않았습니다. DNP 속성은 보존했지만 Capture BOM 제외 설정을 자동 적용한 것은 아닙니다.

한국어 속성은 UTF-8 CSV에 보존했습니다. R547의 논리적 4핀 Kelvin 표현 및 미확정 물리 풋프린트 상태도 원본과 같습니다.

## 재현 자료

- [변환 스크립트](../tools/r2/export_b5_vci_edif.py)
- [새로 내보낸 KiCad 전체 넷리스트](evidence/fresh_netlist.xml) — 로컬 비교 근거이며 휴대용 ZIP에는 제외
- [ZIP 내부 파일의 SHA256 목록](PACKAGE_SHA256.json)

휴대용 ZIP에는 상세 사용법 `README_KO.txt`가 포함되어 있습니다. 이 README는 GitHub에서 보기 위한 안내입니다.
