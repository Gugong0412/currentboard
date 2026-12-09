# INPUT_AUX 접지 심볼 테스트 007

006의 선 3개짜리 접지 그림을 **접속 핀이 있는 GLOBAL_SYMBOL 정의와 인스턴스**로 대체했습니다.
GND 17개, PWR_RTN 6개를 서로 다른 전원 심볼로 정의했습니다. 기존 물리 부품 25개/81핀과 부품 값·연결·좌표는 그대로입니다.

## 가져오기와 확인

1. ZIP을 풀고 `INPUT_AUX_POWER_007.edf`를 Capture 17.2의 새 프로젝트로 import합니다. 이전 006 DSN/cache를 덮어쓰지 마세요.
2. 이전에 정상 로딩된 import 설정을 사용하고 그리드는 0.050 inch / 50 mil로 유지합니다.
3. C200 아래 GND를 클릭합니다. **선 3개가 따로 잡히지 않고 심볼 전체가 선택**되어야 합니다.
4. 선택한 객체가 일반 부품이 아닌 **전원 심볼로 인식되는지**, 접지 이름을 확인/편집할 수 있는지 확인하세요. 모양이 한 덩어리인 것만으로 합격은 아닙니다.
5. 복사본에서 심볼을 이동했다가 undo하고, 원점 접속점에 배선을 붙여 봅니다. 원점과 기존 부품 핀은 50 mil 그리드에 있습니다.
6. GND와 PWR_RTN이 서로 다른 넷인지 net highlighting/export netlist로 확인합니다. U100.9는GND, U100.6/8/17은PWR_RTN입니다.
7. 새 접지 객체가 PCB 부품/BOM 또는 annotation 대상이 되면 **native power-symbol 인식 실패**입니다. 해당 DSN을 제작에 사용하지 말고 import 로그와 객체 속성 종류를 알려주세요.

## 실제 변경

- AUX의 가짜 접지 배선 30개(10곳 × 3개)를 삭제했습니다. 실제 전기적 wire는 유지했습니다.
- INPUT 측 label-only 접지도 포함해 총23개의 접지 심볼을 배치했습니다.
- 심볼 몸체의 선은 cell 내부 GRAPHIC이며 페이지의 WIRE가 아닙니다.
- `ORCADVIEWTYPE=GLOBAL_SYMBOL`, 접속 port의 `IMPLICITPORTCLASS`를 사용했습니다. GND와PWR_RTN은 별도 cell/name/class입니다.
- `joined/portRef`에도 접속을 명시했습니다. 전원 심볼은 실물 부품 추가가 아닙니다.
- J100 아래 기호와NC표시가 겹치지 않도록 GND stub을 오른쪽150mil, 아래1150mil 우회 연장했습니다. 물리 부품과 핀 좌표는 바꾸지 않았습니다.

## 검증 범위와 한계

실제 출력 EDIF 재파싱 → 기존81핀 넷·부품 속성·핀 좌표 비교, 전원접속23핀 검사, 그리드/배선 검사, 잘못된접지이름/단선 검출을 수행했습니다.
**이 PC에서는 Capture 17.2 실행 검증을 하지 못했습니다.** EDIF의 심볼 타입 정보를 넣은 것과 Capture가 실제 native power object로 인식한 것은 구분합니다. 인식 여부가 이번 회사 PC 테스트의 핵심입니다.
인식에 실패하면 반복 추측으로 전체 회로를 변환하지 않고, 회사 Capture에서 기본GND 하나와 PWR_RTN 하나를 배치한 비보안 테스트 도면의 graphical EDIF export 또는 해당 importer 설정을 기준으로 맞춥니다.

## 비교 자료

- `COMPARE.html`: 기존/수정 EDIF 자체 렌더링(실제 Capture 화면 아님)
- `POWER_SYMBOLS.csv`: 23개 객체의 net/좌표
- `REMOVED_DECORATIVE_WIRES.csv`: 제거한 모양용 배선30개
- `ORIGINAL_81_PIN_NETS.csv`: 비교용 원래 핀 연결
- `VALIDATION.json`: 이번 검증과 hash

## 형식 근거

[EDIF-to-Capture translator manual](https://www.scribd.com/document/97429610/DXL1702)의 Special Considerations for EDIF에 전원 심볼 타입 및 implicit global 연결 속성이 설명되어 있습니다. 이는 구형 translator 문서이므로 17.2의 실제 인식은 별도 확인해야 합니다. 외부 문서/설치 파일을 패키지에 복제하지 않았습니다.
