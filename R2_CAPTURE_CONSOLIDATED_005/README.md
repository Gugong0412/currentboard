# 전체 회로도 통합본 005 — Allegro Design Entry CIS 17.2

**이번 파일은 실제 회로도 페이지를 합친 통합본입니다.** 이전 004는 Value 표시만 수정한 버전이었으며, 이번 005에서 기존 36페이지를 **12개 기능 페이지 + 최상위 구성도 1장, 총 13페이지**로 재구성했습니다.

VCI에서 확인한 전원 → 션트 → DUT / INA228 배치를 DIG와 VDDI에도 적용했습니다. 나머지 채널도 션트와 입력 필터·측정 IC를 연결했고, MCU 전원·클록·리셋·디버그 및 USB 커넥터·ESD·절연기를 기능별로 모았습니다. 같은 전원/GND 및 페이지 간 신호에는 넷 라벨을 사용합니다. 모든 전원/GND를 길게 연결하는 배선으로 바꾸지는 않았습니다.

## 가져오기

1. `R2_Capture17_Consolidated_005.zip`을 새 영문 경로에 압축 해제합니다.
2. Allegro Design Entry CIS 17.2에서 기존에 성공한 EDIF Import 설정을 사용합니다.
3. **`R2_ALL_CONSOLIDATED.edf` 하나만 가져오세요.** 페이지별 반복 Import는 필요하지 않습니다.
4. 회사 설치본의 `EDIF2CAP.CFG`와 계층 변환 옵션을 사용합니다. 최상위 회로 지정이 필요하면 **`R2_CONSOLIDATED`**, 뷰는 **`SCHEMATIC`**입니다.
5. 이전 디자인 캐시와 섞이지 않도록 새 출력 폴더/새 디자인으로 저장합니다.
6. 최상위 구성도 1장과 `P01`~`P12` 회로 12장이 있는지 확인합니다. 식별번호와 Value, DNP 상태도 확인합니다.

`edif/`의 개별 파일은 특정 페이지만 따로 검사할 때 쓰는 선택 자료입니다. 전체 가져오기 후 이 파일들을 같은 디자인에 다시 넣으면 부품이 중복되므로 사용하지 마세요. 이번 전체 통합본의 실제 Capture 가져오기 및 DSN DRC는 아직 확인 전입니다.

## 페이지 구성

| 페이지 | 통합 내용 |
|---|---|
| P01_INPUT_AUX | B1 입력 보호 + B2 AUX 5 V |
| P02_VBAT_CTRL | B3 VBAT + B4 CTRL 3.3 V |
| P03_DIG | DIG 전원 + 션트 + INA228 + I²C1 풀업 |
| P04_VDDI_GROUP | VDDI 전원 + VDDI·LPDP·OSC 측정 |
| P05_VCI | VCI 전원 + 션트 + INA228 |
| P06_IO_SYS | IO 1.2 V + SYS 1.8 V + B13 레벨 변환 |
| P07_ANALOG | MOSCATO 공개 자리표시자 + AVDDH1·AVDDH2 S/O·GM 측정 |
| P08_VGH | VGH1 + VGH2 측정 |
| P09_VGL | 부유 전원 + 절연 I²C + VGL1·2 측정 |
| P10_MCU | MCU + 디커플링 + 클록 + 리셋·부트·SWD + 표시등·서비스 TP |
| P11_USB | USB-C 커넥터 + ESD + ADuM4160 + MCU 측 직렬 저항 |
| P12_DUT_TEST | DUT 커넥터 + 나머지 테스트 포인트 |

## 비교 방법

압축 해제 후 `COMPARE.html`을 브라우저에서 엽니다. 탭으로 통합 페이지를 선택하고 **회로 영역**을 선택하면 페이지 내부의 한 회로를 크게 볼 수 있습니다. ‘KiCad 원본과 비교’를 켜면 관련된 원본 페이지를 선택해 나란히 볼 수 있습니다. HTML은 외부 서버나 라이브러리 없이 동작합니다.

`reference/converted/`의 SVG는 실제 생성된 EDIF를 다시 읽어 렌더링한 참고 이미지이며, Capture 화면 캡처가 아닙니다. 원본 KiCad SVG는 `reference/kicad/`에 있습니다.

## 검증 및 보존

- 379개 부품, 1,035개 핀, 181개 이름 있는 넷, 19개 NC 핀 유지.
- 통합 계층을 실제 `portRef` 연결로 펼친 결과를 KiCad 네이티브 XML과 비교.
- 직렬화된 EDIF에서 핀 좌표와 실제 배선을 다시 읽어 접속·분리 상태 검사. 접속점 없는 교차는 비접속이며, 다른 넷의 끝점/T 접촉은 오류로 검사.
- 모든 Value·Population·기존 인스턴스 속성·핀 정의를 대조. 379개 Value 표시 참조 검증.
- 원본 `R2_REPAIRED_008` 66개 파일의 SHA256을 기존 네이티브 검증 입력과 대조하고 작업 전후 불변 확인.
- 계층 단선/서로 다른 넷 단락을 의도적으로 넣은 시험에서 검증기가 검출함을 확인.
- 승인된 12채널 구조, SRC 피드백 실장 선택, VGL1·2 polling, 절연 도메인, MOSCATO 공개 자리표시자 유지.

`checks/VALIDATION.json`, `checks/FLATTENED_PIN_NETS.csv`, `checks/GRAPHICAL_WIRE_CHECK.csv`, `checks/PAGE_MAP.csv`에 결과와 대응표를 제공합니다. `checks/NATIVE_REFERENCE_NETLIST.xml`은 이번 대조에 사용한 기존 KiCad 검증 넷리스트입니다. 원본 회로 변경이 없으므로 새 KiCad ERC를 실행하지 않았으며, 이 검사는 실제 Capture 변환 결과/DRC를 대신하지 않습니다.

## 변경 기록

- 005: 전체 회로도의 기능별 페이지 통합, 외장 부품 연결 배치, 직접 Kelvin 배선, MCU/USB 기능 통합, Reference와 Value 표시 유지.
- 004: Value 표시 참조만 수정. 페이지 통합 미적용.
- 003: VCI 한 장 배치 검토본. 사용자 Capture 로딩 확인.
- 002: 기존 35개 하위 회로 + 최상위 1장 전체 통합 Import.

이전 원본과 001~004 결과는 보존했습니다. 재생성은 `python tools/r2/build_capture_consolidated.py`로 수행하며 `layout_sources/`는 배치 참고용 동결 입력입니다. 연결·부품 값의 기준은 항상 검증된 R2-008 네이티브 넷리스트와 기존 부품 속성입니다.
