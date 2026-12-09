# Capture 008 데이터시트 재대조 보고서

[GitHub에서 읽는 전체 보고서](REVIEW_KO.md) · [HTML 보고서](REVIEW.html) · [27개 항목 재대조표](RECONCILIATION.csv) · [검증 결과](VALIDATION.json)

검토 대상: `R2_CAPTURE_FINAL_008/R2_ALL_FINAL_008.edf`.
기준 회로 커밋: `06169cd3c3f62ee769500ba90c659ba8fb7ad4bb`.
EDIF SHA256: `47b9a0c0736c55587e63cbf2003dead610f9ce642d5d7cc3ef8678b59954a707`.

## 결론

008의 379개 부품 속성과 1,035개 물리 핀 연결은 005 및 native 기준과 일치합니다. 기존 27개 검토 항목의 설계 판정은 유지합니다. 그리드·심볼 변경을 설계 문제 해결로 처리하지 않았습니다. 현재 자료만으로 제작 적합성을 확정할 수 없습니다. 이번 작업에서는 회로·BOM·펌웨어를 수정하지 않았습니다.

|항목|008 재대조 결과|남은 일|
|---|---|---|
|PWR_RTN / F06|U100 6·8·17번은 PWR_RTN, 9번은 GND. PWR_RTN 전원 심볼 0개|PCB에서 두 넷을 임의로 합치지 않음|
|접지·그리드 / F27|12페이지 핀·배선 도형과 50 mil 정렬 재검사 통과. GND/GND_F/USB_GND 분리|회사 PC의 전체 Capture import, DRC, export netlist 필요|
|DIG ALERT / F01|SOVL 400, ADCRANGE 0, 20Ω → 100µA. 정상 평균 1.5–3mA보다 낮음|알람 목적과 실제 적용 펌웨어 확인 후 문턱 협의|
|측정 모드 / F13·14|12채널 모두 shunt-only continuous, AVG 1. DIG 540µs, 나머지 4120µs|VBUS 최신값/전력 표시를 가정하지 않음. 평균 구간과 실제 코드 확인|
|LDO / F03·09|실제 저항값으로 6개 분압 계산 재확인. DIG/VCI 포함 SRC feedback 유지|허용 DUT 전압, IFB·공차·배선·과도 오차 예산 확정|
|VGL / F18|두 INA의 GND_F·F_3V3 및 MCU ALERT 미연결 확인|polling 유지, 외부 계측기·케이블의 접지 단락 방지|
|RFM / F19|220Ω 부하 계산 유지. 데이터시트 최소 부하는 0%; 10% 미만에서는 일부 사양 미충족 가능|10%를 동작 자체의 필수 최소 부하로 표현하지 않음. 실제 출력/발열 조건 확인|
|구매·물리 설계 / F02·20·27|자동 추출한 FIT/PLACEHOLDER 구매품·풋프린트 미완료 239개|MPN/패드/PCB 승인, MOSCATO 사내 인터페이스 조건 필요|

## 출처 재확인 범위

보관 PDF 11종의 관련 application/핀/정격 항목을 다시 읽었습니다. TPS2660 p.26의 RTN 분리, TPS62130A Table 9-2, TPS7A90 p.5 IFB와 p.20 capacitor derating, INA228 p.5/23/28, ISO1641 bus 용량, TPS7A16 출력 capacitor, RECOM p.1 Note 3, SN74AXC2T45 Ioff, TI ESD 핀 표, PJ-102AH p.2 도면을 사용했습니다.

로컬 PDF가 없는 ADuM4160 Rev.E(p.9·12), STM32 DS9826 Rev.6, YAGEO RT V.17, Coilcraft XFL4020-222MEC는 제조사 웹 원문을 다시 확인했습니다. ADuM 핀 표 페이지 참조는 p.9로 바로잡았습니다. 정확한 구매 MPN이 미정인 수동소자와 GCT/Abracon 실물 도면 대조는 완료 처리하지 않았습니다. 출처 링크·판본·보관 PDF 해시는 [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json)에 있습니다.

## 읽는 방법과 한계

저장소 전체를 내려받아 이 폴더의 REVIEW.html을 브라우저로 여세요. 검색으로 F01, VCI, B8 등을 찾을 수 있습니다. 회로 이미지는 실제 008 렌더링을 참조합니다. GitHub 웹에서는 이 요약과 CSV를 바로 볼 수 있습니다.

정적 대조는 실제 PCB의 안정도·노이즈·기동·발열 시험을 대신하지 않습니다. KiCad ERC/Capture DRC를 이번 보고서 작업에서 새로 실행하지 않았으며, 실제 firmware 실행 코드와 MOSCATO 내부 회로도 범위 밖입니다. 변경안은 사용자와 논의 후 별도 적용합니다.

재현 순서: `python R2_DATASHEET_REVIEW_008/build_report.py`, `python R2_DATASHEET_REVIEW_008/reconcile.py`, 이후 `check_report.cjs`로 HTML 확인.
