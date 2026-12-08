# 전체 회로도 — Capture 17.2 변환 001

R2-008의 **35개 회로 페이지와 최상위 구성도 1장**을 개별 EDIF로 변환했습니다. 일반 저항·0Ω 점퍼·션트 **127개**를 지그재그 심볼로 바꾸고, 부품 참조번호와 Value의 기본 표시 정의를 보완했습니다. 회로의 값·핀 연결·DNP/FIT는 변경하지 않았습니다.

**Capture 17.2에서 이번 전체 변환본의 실제 가져오기는 아직 확인 전입니다.** 아래 검증 수치는 로컬 EDIF 대조 결과입니다.

## 먼저 다운로드

- [회사 PC용 전체 ZIP](../R2_Capture17_All_001.zip) — 파일 화면의 **Download raw file**로 다운로드
- [상세 사용법](README_KO.txt)
- [비교 문서](COMPARE.html) — ZIP 전체를 압축 해제한 뒤 `COMPARE.html`을 브라우저로 열기. GitHub 코드 화면에서는 실행되지 않습니다.
- [페이지별 EDIF](edif)
- [전체 핀 연결표](checks/ALL_PIN_NETS.csv), [소자 속성표](checks/ALL_PART_PROPERTIES_UTF8.csv), [페이지 간 넷 대응표](checks/CROSS_SHEET_NETS.csv)

## 이번 변경

| 항목 | 이전 B5 시험본 | 이번 전체 변환본 |
|---|---|---|
| 범위 | B5_VCI 1장 | 회로 35장 + 구성도 1장 |
| 저항 | KiCad 사각형 | ANSI 지그재그 127개 |
| 참조번호 표시 | 내부 인스턴스 이름 표시 정의 | `designator` 기반 참조번호 표시 정의 |
| Value | 인스턴스 값만 존재 | 심볼 기본 Value와 표시 정의 + 인스턴스 값 |
| 비교 | 원본 SVG + CSV | 원본/EDIF 좌우 비교 HTML + 양쪽 SVG + CSV |

원본에 비해 참조번호·Value 표시 내용은 유지하고, 넷 라벨의 세로 위치를 조금 올려 배선 위에 글자가 겹치지 않도록 했습니다. 90° 회전 인덕터와 4핀 Kelvin 션트의 핀 좌표는 보존했습니다.

## 가져오기

1. ZIP 전체를 `C:\Temp\R2_Capture_All_001` 같은 새 영문 경로에 풉니다.
2. 먼저 `COMPARE.html`에서 페이지를 선택해 원본과 변환 미리보기를 확인합니다.
3. Capture 17.2의 **File → Import Design → EDIF**에서 `edif/B5_VCI.edf`를 선택합니다.
4. Configuration에는 회사 PC의 17.2 설치본 `EDIF2CAP.CFG`를 사용합니다. 이전 시험본과 다른 새 출력 폴더로 가져와 기존 캐시 심볼 재사용을 피합니다.
5. U540/R540 등의 참조번호와 값, 저항 모양을 먼저 확인한 뒤 나머지 페이지도 각각 가져옵니다.

이번 파일은 **Lite용 개별 디자인**입니다. 최대 페이지당 부품 35개, 연결 넷 42개입니다. 전체를 한 디자인에 합치면 Lite 제한을 초과합니다. 최상위 `DDI_Phase2_2_R2.edf`는 구성도 그림이며, 하위 페이지를 전기적으로 연결하는 통합 계층 프로젝트가 아닙니다. 분리된 디자인 사이에는 실제 전기 연결이 생기지 않으므로 `CROSS_SHEET_NETS.csv`로 대응을 확인합니다.

## 비교 레퍼런스

- `reference/kicad/`: KiCad CLI 10.0.7에서 직접 내보낸 원본 36장
- `reference/converted/`: 생성한 EDIF를 다시 읽어 그린 36장. **Capture 화면 캡처가 아닙니다.**
- `checks/<페이지>_pins.csv`: 해당 페이지의 모든 핀과 기대 넷
- `checks/ALL_PART_PROPERTIES_UTF8.csv`: 값·실장 여부·MPN·풋프린트·한글 메모
- `reference/qa/`: 로컬 시각 점검용 그림. 휴대용 ZIP에서는 제외

## 검증 결과

| 확인 항목 | 결과 |
|---|---|
| 원본 계약·BOM·펌웨어 정의 및 새 KiCad 넷리스트 | 8,437개 대조 항목 통과 |
| 새 KiCad ERC | 위반 0건, 기존 ERC 설정 유지 |
| 전체 소자 | 379개, 누락·중복 없음 |
| 전체 핀 | 1,035개, 새 넷리스트와 일치 |
| 미연결 핀 | 19개, 연결되지 않은 상태 유지 |
| 저항 스타일 변경 | 127개, 값·핀·넷 유지 |
| 참조번호/Value 표시 정의 | 소자당 2개, 총 758개 |
| 원본 파일 | 66개 파일 해시 유지 |

[EDIF 검증 상세](checks/VALIDATION.json) · [새 KiCad 검증 결과](evidence/native/verification_summary.json) · [ERC](evidence/native/erc_report.json)

실제 Capture의 가져오기·표시·넷리스트·DRC는 회사 PC에서 확인해야 합니다. 기본 표시를 보완했지만 설치본 설정이 표시를 덮어쓰는 경우에는 속성 표시 확인이 필요합니다. 값이 보인다는 사실만으로 연결이 검증된 것은 아닙니다.

## 유지한 조건과 범위

- 원본 [R2_REPAIRED_008](../R2_REPAIRED_008)은 변경하지 않았습니다. 승인된 12채널과 VGL1/2 polling을 유지합니다.
- MOSCATO는 공개 원본의 자리표시자만 포함합니다. 회사 회로 구현은 포함하지 않았습니다.
- 9개 PWR_FLAG는 KiCad ERC 전용 표시이므로 비교용 그래픽으로 옮겼습니다. Capture 부품/전원 구동 선언으로 바꾸지 않았습니다.
- 19개 NC 핀은 unjoined 포트와 NC 표시로 남겼습니다. Capture의 DRC 예외가 자동 설정된 것은 아닙니다.
- DNP/FIT는 속성과 Value 주석으로 보존했습니다. Capture BOM 제외/variant 설정은 별도입니다.
- `SourceFootprint`는 원본 식별자이며 회사 PCB 풋프린트나 CIS DB에 연결한 상태가 아닙니다.
- 각 단일 페이지에서는 로컬 넷의 `/페이지/` 접두사를 줄여 표시했습니다. 원래 이름은 CSV에 보존했으며, 여러 페이지를 수동 병합할 때 계층 범위를 다시 확인해야 합니다.

## 변경 이력·재현

[변경 기록](CHANGELOG.md), [변환 스크립트](../tools/r2/export_capture_all.py), [EDIF 미리보기 생성기](../tools/r2/render_capture_reference.py), [패키지 생성기](../tools/r2/package_capture_all.py).

기술 참고: [EDIF2CAP 변환기 설명서](https://www.scribd.com/document/97429610/DXL1702)의 참조번호 매핑 및 속성 표시 정의를 참고했습니다. 이번 수정은 실제 17.2 가져오기 확인을 대신하지 않습니다.
