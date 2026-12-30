# R014 / Capture 017 V11 회로도

## Capture 17.2에서 열기

ZIP을 풀고 새 설계에 `Capture/R2_COMPACT_017_V11.edf`를 한 번 가져온다. 기존 V10 설계와 라이브러리 캐시는 보존한다. 루트와 P01~P17이 포함된다. SVG는 EDIF에서 생성한 참고 그림이다. KiCad는 `KiCad/DDI_Phase2_2_R2.kicad_pro`에서 연다.

## 션트와 측정 정의

|위치|대상|기존 V10|V11|정격 목표|
|---|---|---|---|---|
|P11|DIG R507, R509|10 Ω 두 개 병렬|6.8 Ω 두 개 병렬, 합성 3.4 Ω|각 0.5 W|
|P12|AVDDH2 S/O R747|3.01 Ω|3.4 Ω|0.25 W|
|P12|AVDDH2 GM R767|10 Ω|5 Ω|0.25 W|
|P12|VCI R547|100 Ω|100 Ω 및 기존 FB 유지|0.25 W|

V10 검토서의 VCI 20 Ω 제안은 적용하지 않았다. MOSCATO와 12채널 구성은 유지했다. 주문용 부품번호가 확정되지 않은 변경 저항 4개는 KiCad/BOM.csv에 TBD로 표기했다. 기존 패드 적합성, ±0.1%, 25 ppm/°C 이하, 고온 감경과 단락 보호를 구매 전에 확인한다. 특히 DIG는 1206 패드에서 개별 0.5 W 충족 여부가 미확정이다.

KiCad/Firmware_Definitions.h와 firmware_definitions.json에 U700, U740 약 91.912 nA/LSB, U760 62.5 nA/LSB를 적용했다. ADCRANGE 0, SHUNT_CAL 4096 유지. U700의 100 µA 활동 감지용 SOVL은 340 µV ÷ 5 µV = 68 (0x0044)이다. 실제 펌웨어 적용과 실측 교정은 별도다.

## 계층 포트 및 DRC

V10의 일괄 INOUT 257개를 출력 84개, 입력 119개, 양방향 54개로 분류했다. 전원은 공급 페이지, ALERT와 PG는 발생 페이지, 제어 신호는 구동 페이지를 기준으로 잡았다. GND, PWR_RTN, USB 데이터, 양방향 I²C 등은 INOUT 유지. 절연기 뒤 단방향 SCL_F1/F2는 P16 출력이다. 부품 핀 속성 및 DRC Matrix는 변경하지 않았다. 상세 비교는 checks/PORT_DIRECTION.csv 참조.

- 동일한 DRC 규칙으로 ORCAP-1628(기존 52건), 1829(136건), 1600(2건)의 변화를 확인한다. ALERT_VGH1_N은 P13 Output, P03 Input으로 들어오는지 먼저 확인한다.
- EDIF에서 출력 핀이 양방향 계층 포트와 직접 연결되던 35개 페이지 넷의 해당 조합은 제거했다. 이 수치는 Capture 메시지 건수와 일대일로 대응하지 않는다. Passive와 Open Collector의 변환 속성 때문에 1829가 남을 수 있다.
- ORCAP-1600은 J1311.1과 J1311.3의 외부 점퍼 전용 두 넷일 때만 기존 의도에 해당한다. Capture 17.2 실제 Import, DSN 넷리스트 및 DRC는 미검증이다.

## 정적 검증

KiCad CLI 10.0.7로 넷리스트, ERC, SVG를 새로 생성했다. 원본 V10 ZIP 대비 406개 부품 중 저항 4개와 LOGO1500 버전 문자열 변경. 1,233핀 넷 변경 0건. ERC 오류 0건, 기존 단독 라벨 경고 2건. EDIF 계층을 풀어 XML과 대조하고 406개 표시값, 100 mil 그리드 및 페이지 연결을 확인했다. checks 폴더에 결과를 포함했다.
