# Capture013 — DIG 5Ω + SRC 피드백

**R2_ALL_SRC5_013.edf** 하나를 새 Capture/Allegro Design Entry CIS17.2 프로젝트로 import합니다. 최소 pin spacing/배선 그리드0.100inch(100mil), 추가축소 없음. 기능별12페이지+ROOT1장. 이전012를 덮어쓰지 않습니다.

|항목|013 설정|
|---|---|
|DIG R507|5Ω, 정확한 MPN 미확정(TBD)|
|DIG 피드백|R505 DNP / R506 FIT, SRC 설정1.24V|
|VCI|R545 FIT / R546 DNP, DUT 피드백 유지|
|VDDI|R525 DNP / R526 FIT, SRC 유지|

새 소스는 KiCad R2_REPAIRED_010입니다. fresh XML/ERC와 대조했습니다. 379부품/1035핀/12채널/19NC/214접지심볼 유지. 100mil 핀·배선·라벨 좌표와 개별핀 표시, PWR_RTN 라벨전용 유지.
P03에서 R507=5R, R505=0R[DNP], R506=0R인지 확인하세요. Value는 라이브러리/인스턴스 모두 반영했습니다. 전체 DSN의 연결과 실제 NC 속성/DRC는 회사 PC에서 확인이 필요합니다. 미리보기는 EDIF 렌더링입니다.

COMPARE.html은012/013 비교. checks/CHANGES.csv 및 FEEDBACK_PATHS.json에 실제 속성변경과 실장 경로 검증이 있습니다.
R507은기존20Ω MPN을 제거하고 TBD로 표시했습니다. 5Ω/0.1%/25ppm이하/1W이상은 선정목표이며 확정구매품 사양이 아닙니다. 기존2512 Kelvin 분리패드 footprint는 유지하되 구매품 치수와 최종대조가 필요합니다. 5.1Ω로 임의대체 금지.

전류환산 정의는5Ω/62.5nA per count/SHUNT_CAL4096. 기존잠정100µA ALERT기준 보존을 위해 SOVL0x0064로 환산. 정상동작전류보다 낮은 임계값이며 보호설정 승인은 아닙니다. 정의파일 수정만 했고 실행펌웨어 반영은 별도입니다.
DIG분압전류는 션트를 우회하고 VCI분압전류는 포함됩니다. ±10mV 정확도/전환응답,실제PCB동작 및 VCI DUT루프는 보증하지 않습니다. 추가AC보상/방전저항은 적용하지 않았습니다. 제작HOLD.
