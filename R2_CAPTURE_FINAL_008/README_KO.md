# R2 전체 Capture 수정본 008

## 회사 PC에서 사용할 파일

`R2_ALL_FINAL_008.edf` 하나를 새 Capture 17.2 프로젝트로 import하세요.
12개 기능 페이지와 ROOT 1개가 함께 들어갑니다. 각 페이지를 따로 import할 필요는 없습니다.
개별 확인용 파일은 `edif/`에 있습니다. 기존005/006/007 DSN/cache를 덮어쓰지 않는 별도 프로젝트에서 시작하세요.
이전 INPUT_AUX에서 확인한 importer 설정을 사용하고 최소 pin spacing/배선 그리드는0.050 inch(50mil)로 설정합니다.

## 적용 범위

- 전체12개 기능 페이지의 부품 핀·배치·wire vertex·net label 접속점·계층 포트를50mil로 정렬했습니다.
- 동일 좌표는 같이 옮기고, 서로 다른 좌표는 합치지 않습니다. 이미 맞는 좌표는 최대한 유지합니다.
- GND, GND_F, USB_GND는 전기적 접속점을 가진 GLOBAL_SYMBOL입니다. 세 이름은 서로 다른 넷입니다.
- **PWR_RTN은 모든 페이지에서 전원/접지 심볼을 사용하지 않고 wire+넷 라벨로만 연결합니다.** ROOT의 계층 연결은 유지합니다.
- 기존 접지 모양용 wire/graphic stroke 546개를 제거하고 실제 접지 심볼 214개로 교체했습니다.
- 부품 Value 표시, 지그재그 저항, 기능별 통합12페이지 구조는 유지했습니다.
- 기존379개 부품/1035핀/12 INA228채널 연결·Value·MPN·Population(DNP 포함)·논리 pin 정의를 보존했습니다.
- VGL1/2 polling, DIG/VCI SRC feedback, MOSCATO 공개 placeholder와 회로 값은 변경하지 않았습니다. 데이터시트 검토보고서의 미승인 변경안은 적용하지 않았습니다.

## 확인 순서

1. INPUT_AUX에서 U100 RTN/EP 및R103/C101 하단에 **PWR_RTN 글자만** 있는지 확인합니다. GND와 연결하면 안 됩니다.
2. VBAT_CTRL, VDDI_GROUP, MCU, VGL 등에서 부품을 옮기지 않고 핀에 새 wire를 연결할 수 있는지 확인합니다. 확인용 wire는 undo합니다.
3. 접지 그림은 한 객체로 선택되고, 일반 PCB 부품이 아닌 전원 심볼로 인식되어야 합니다.
4. GND_F/USB_GND가 GND로 합쳐지지 않는지 highlighting과 netlist로 확인합니다. 가상접지객체가 PCB/BOM 부품으로 나타나면 사용을 멈추고 import 로그를 확인합니다.
5. 전체 DSN의 DRC 및 export netlist를 원본과 비교합니다. 원본 비교표는checks/PHYSICAL_PIN_NETS.csv입니다. Capture 형식 차이에 따른 이름/계층 표현은 고려해야 합니다.

## 검증과 한계

실제 전체 출력 EDIF를 다시 읽고 계층을 평탄화해 원본1035핀의 연결을 비교했습니다. 개별 파일과 전체 파일 각각의 핀/배선 도형도 확인했습니다.
GND↔PWR_RTN 단락 및 계층 연결 누락을 의도적으로 만든 음성 대조에서 검출을 확인했습니다.
기존 원본 파일206개의 hash가 변하지 않았습니다.
사용자가 INPUT_AUX007의 적용을 확인했지만 **전체008의 Capture17.2 import/DSN/DRC는 이 PC에서 실행하지 않았습니다.** 미리보기는 EDIF 렌더링이며 Capture 화면이 아닙니다.

## 파일 안내

- COMPARE.html: 005/008 페이지별 비교, 확대
- reference/after/: 전체 EDIF에서 렌더링한 SVG
- checks/VALIDATION.json 및PAGE_VALIDATION.json: 전체/페이지별 검증
- checks/POWER_SYMBOLS.csv: 실제전원심볼 위치 및접지도메인
- checks/PIN_GRID_BEFORE_AFTER.csv: 원래핀과정렬후좌표
- checks/ALL_PART_PROPERTIES.csv: 기존부품속성(변경없음)
- checks/SOURCE_SHA256.json: 원본보존 hash

## 변경 기록

005: 12개기능페이지 통합 → 006: INPUT_AUX 그리드수정 → 007: INPUT_AUX 전원심볼시험 → **008: 전체페이지 적용 + PWR_RTN 라벨전용 처리**.
이전파일은비교·복구용으로보존했습니다.
