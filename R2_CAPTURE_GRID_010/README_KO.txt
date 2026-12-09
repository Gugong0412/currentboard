# Capture 100 mil 전체 수정본 010

## 사용할 파일

**R2_ALL_GRID_010.edf** 하나를 새 Capture 프로젝트로 import하세요. 12개 기능 페이지와 ROOT가 함께 들어갑니다. 기존 008/009는 보존했습니다.

## 변경 방식

009의 부품·핀·배선·라벨·계층 포트·문자·NC X·접지 심볼·페이지 크기를 가로/세로 모두 2배 확대했습니다. 50 mil 접속 좌표가 100 mil(0.1 inch) 좌표가 됩니다. 좌표를 개별 반올림하지 않아 기존 간격과 배선 형태를 유지합니다. Fit to Page에서는 이전과 비슷하게 보입니다. 최대 페이지 폭은46.9 inch이며 페이지 치수는 checks/PAGE_VALIDATION.json에 있습니다. 이는 회로도 표시 크기이고 실물 PCB 풋프린트 크기를 바꾸는 작업이 아닙니다.

## Import 및 편집 설정

1. 기존 cache와 섞이지 않도록 새 프로젝트로 import합니다.
2. Import 최소 pin-to-pin spacing을 선택할 수 있으면 **0.100 inch**로 설정합니다. 추가 0.5배 축소 또는 50 mil 변환은 하지 않습니다.
3. 페이지가 잘리면 Schematic Page Properties → Page Size에서 생성된 크기를 수용하는 Custom 크기를 사용합니다. Grid Reference의 Width는 변경할 필요가 없습니다.
4. 편집 그리드는 기준 pin-to-pin 0.100 inch, Options → Preferences → Grid Display의 Schematic Page Editor를 **1/1**, Pointer snap to grid를 켜서 사용합니다. 기존 프로젝트의 기준값이0.050 inch라면 1/1만 바꾸는 것으로100mil이 되지 않으므로 새 import의 기준 간격부터 확인합니다.
5. INPUT_AUX, MCU, VGL 등에서 핀에 배선을 붙여 확인한 후 undo하고, 전체 DSN DRC와 export netlist를 확인합니다.

## 검증·유지 사항

전체/개별 EDIF를 다시 읽어 기존379개 부품 속성·1,035핀 연결·12채널과 비교했습니다. 214개 가상 접지 심볼은 실물 BOM과 구분합니다. 부품 핀 절대좌표/심볼 내부 핀 좌표/instance origin/배선 vertex/넷 라벨 접속점/계층 포트가100mil 격자 위에 있는지 검사했습니다. 전체 변환을 역으로1/2 축소하면 원본 EDIF 구문과 정확히 일치하는지도 검사했습니다.

009의 NC 19개 핀 선과 X, PWR_RTN 배선+라벨 전용, GND/GND_F/USB_GND 분리는 유지됩니다. 부품 Value·MPN·DNP와 펌웨어는 변경하지 않았습니다. 008 데이터시트 보고서의 전기적 미해결 항목도 그대로입니다.

**확인 한계:** 실제 Capture17.2 import/DSN/DRC는 미실행입니다. NC X는 그래픽이며 실제 Is No Connect 속성은 보증하지 않습니다. 임의 배율 변환을 적용한 importer 결과까지 정렬을 보증하지 않습니다.

COMPARE.html은009/010비교, checks/PIN_COORDINATES.csv는전후 핀 좌표입니다.
