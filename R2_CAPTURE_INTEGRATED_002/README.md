# Design Entry CIS 17.2 — 전체 회로 한 번에 가져오기

**이번에는 `R2_ALL_IN_ONE.edf` 하나만 Import합니다.** Allegro Design Entry CIS 17.2의 정식 라이선스 환경을 대상으로 만든 통합 시험본입니다. 실제 17.2에서의 가져오기와 표시 결과는 회사 PC에서 확인해야 합니다.

- [통합 ZIP 다운로드](../R2_Capture17_Integrated_002.zip)
- [통합 EDIF](R2_ALL_IN_ONE.edf)
- [상세 사용법](README_KO.txt)
- [원본/통합 변환 비교 HTML](COMPARE.html) — ZIP 전체를 풀고 로컬 브라우저에서 열기
- [계층 연결을 펼쳐 검증한 핀 연결표](checks/FLATTENED_PIN_NETS.csv)
- [검증 결과](checks/VALIDATION.json)

## 한 번에 가져오는 순서

1. ZIP 전체를 새 영문 경로에 압축 해제합니다.
2. **Allegro Design Entry CIS 17.2 정식 라이선스**로 실행합니다. Lite로 실행하지 않습니다.
3. **File → Import Design → EDIF**에서 `R2_ALL_IN_ONE.edf`를 선택합니다.
4. 회사 설치본의 `EDIF2CAP.CFG`를 사용하고, 이전 변환본과 다른 새 출력 폴더를 지정합니다.
5. 계층 변환(`Translate Hierarchy` 등) 옵션이 보이면 활성화합니다. 최상위 회로를 지정하는 항목이 있다면 **`R2_INTEGRATED`**, 뷰는 **`SCHEMATIC`**입니다. 개별 부품/심볼만 가져오는 옵션은 선택하지 않습니다.
6. 변환 후 생성된 디자인에서 최상위 연결도와 35개 하위 회로가 있는지 확인하고 DSN으로 저장합니다. 설치본에 따라 출력 파일 구성은 달라질 수 있습니다.

파일 하나를 가져오는 작업입니다. 35개 파일을 반복 선택할 필요가 없습니다.

## 이전 001과 다른 점

| 항목 | 001 개별 변환 | 002 통합 변환 |
|---|---|---|
| 입력 파일 | 페이지별 EDIF | **EDIF 한 개** |
| 페이지 간 전기 연결 | 독립 디자인, 대응표만 제공 | **343개 계층 포트와 최상위 넷으로 연결** |
| 최상위 페이지 | 구성도 그림 | 연결 정보를 가진 계층 연결도 |
| 대상 환경 | Lite에서 개별 시험 | 정식 Design Entry CIS/Capture |

원본의 이름 있는 넷 181개를 유지합니다. 여러 페이지에서 공유하는 넷은 계층 포트로 올려 최상위에서 연결하고, 각 페이지 안의 로컬 넷은 해당 페이지 내부에 둡니다. 원본 KiCad 파일은 변경하지 않았습니다.

## 검증

- 379개 소자, 1,035개 핀, 미연결 19핀 유지.
- 35개 하위 페이지 + 최상위 페이지 = 총 36개 회로 페이지.
- 전체 계층의 `portRef` 연결을 재귀적으로 따라가 평탄화한 결과, 기존에 새로 생성한 KiCad 넷리스트와 핀별 연결 그룹 및 넷 이름 일치.
- 일부 계층 연결을 끊거나 다른 넷과 단락시키는 시험에서 검증기가 오류를 검출함.
- 부품 값·Population은 원본 속성표와 일치. 지그재그 저항·참조번호/Value 표시 정의는 001에서 유지.
- 원본 66개 파일 해시 유지. 회로 변경이 없어 KiCad ERC는 001에서 생성한 0건 결과를 기준으로 사용했으며, 002에서는 계층 변환 연결을 추가 검증함.

**이는 실제 Capture가 같은 DSN 연결을 생성했다는 검증은 아닙니다.** 회사 PC에서 가져온 뒤 전체 넷리스트와 변환 로그를 보내주시면 실제 결과와 다시 대조할 수 있습니다. DRC, CIS DB, PCB 풋프린트 매핑은 별도입니다.

## 레퍼런스

`COMPARE.html`의 왼쪽은 원본 KiCad SVG, 오른쪽은 **통합 EDIF를 다시 읽어 만든** SVG입니다. 실제 Capture 캡처가 아닙니다. 최상위 비교에서는 왼쪽이 원본 구성도, 오른쪽이 추가된 A0 계층 연결도이므로 배치가 다릅니다. 각 하위 페이지에는 원래 배선 위치에 계층 포트 표시가 추가됩니다.

- `checks/HIERARCHICAL_PORTS.csv`: 343개 계층 포트와 원래 넷 대응
- `checks/HIERARCHY.json`: 하위 회로별 포트 수
- `checks/ALL_PART_PROPERTIES_UTF8.csv`: 원본 값·실장·MPN·풋프린트·메모
- `checks/*_pins.csv`: 페이지별 원본 핀 연결
- `reference/kicad/`, `reference/converted/`: 원본 및 통합 EDIF SVG 각 36장

기존 001과 최초 B5 시험본은 삭제하지 않았습니다. 승인된 12채널, VGL1/2 polling, MOSCATO 자리표시자 및 미확정 사항을 그대로 유지했습니다. PWR_FLAG/NC/DNP의 Capture 쪽 처리 한계도 001과 같습니다.

## 변경 기록

2026-12-08: 사용자가 Allegro Design Entry CIS 17.2 사용 가능함을 확인하여, 개별 페이지 변환에 통합 계층 EDIF를 추가했습니다. 로컬 연결 검증 및 비교 자료 생성 후 기존 `codex/capture17-all-sheets` 브랜치에 업로드합니다.

재현 스크립트: [build_capture_integrated.py](../tools/r2/build_capture_integrated.py).
