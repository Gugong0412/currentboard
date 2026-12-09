# R2-011 / Capture014 — VCI SRC 피드백 및 MCU 핀 문서

사용자 승인에 따라 VCI를 DUT 피드백에서 SRC 피드백으로 변경했습니다. 010/013 원본은 보존했습니다.

|항목|010/013|011/014|
|---|---|---|
|R545 DUT 점퍼|FIT|DNP|
|R546 SRC 점퍼|DNP|FIT|
|VCI 조정 기준|DUT 3.0V|SRC 3.0V|
|VCI 션트 R547|100Ω|동일|
|DIG|5Ω / SRC 1.24V|동일|
|VDDI|SRC 피드백|동일|

점퍼는 정확히 하나만 실장합니다. VCI150µA에서 션트 강하는15mV이며 배선·전원 오차는 별도입니다. VCI 분압전류는 이제 션트를 우회하므로 DUT 측정값에서 분압전류를 차감하지 않습니다. 전류 환산계수와 레지스터 숫자는 모두 유지했습니다. 정책 설명만 동기화했으며 실행 펌웨어는 수정하거나 검증하지 않았습니다.

## 검증 결과

- KiCad10.0.7 새 넷리스트/ERC: 8,437항목 통과, 이슈0, ERC0.
- 010 대비 물리 핀 연결 전체 동일. 변경 실장 부품은 R545/R546 두 개뿐.
- Capture014: 379부품/1,035핀/12채널/13페이지. 각 부품 속성과 핀 연결을 새 넷리스트와 대조.
- DIG SRC/VCI SRC/VDDI SRC 실장 경로 확인. 두 점퍼 모두 실장/모두 미실장인 잘못된 선택을 검출하는 검사 통과.
- 100mil/개별핀/외부 공통배선/19NC/214접지심볼/PWR_RTN 라벨전용 유지.
- Capture 비교 뷰어13탭/26이미지/링크/확대/전후비교 정상. P05에서 R545 DNP, R546 실장 표시 육안 확인.
- KiCad 전체36페이지 SVG 생성. U1100 물리48핀 문서·CSV 생성, 010 대비 MCU 배선 불변 확인.
- 원본010/013 해시 보존. 증거는 native 및 Capture014/checks 참조.

## 파일

- [MCU 핀별 설명](../R2_REPAIRED_011/MCU_PIN_GUIDE_KO.md) · [CSV](../R2_REPAIRED_011/MCU_PIN_MAP.csv)
- [KiCad011 안내](../R2_REPAIRED_011/README_R011_KO.md) · [전체 SVG](../R2_REPAIRED_011/svg) · [KiCad ZIP](../R2_KiCad_SRC_011.zip)
- [Capture014 사용법](../R2_CAPTURE_SRC_014/README_KO.md) · [Capture ZIP](../R2_Capture17_SRC_014.zip) · [전후 비교](../R2_CAPTURE_SRC_014/COMPARE.html)
- [새 검증 결과](native/verification_summary.json) · [Capture 검증](../R2_CAPTURE_SRC_014/checks/VALIDATION.json)

## 남은 사항

R507의 정확한5Ω 구매품과 풋프린트 적합성 등 기존 미확정 항목을 유지합니다. 실제 Capture17.2 import/DSN/DRC, PCB 전원 과도응답·정확도·펌웨어는 미검증이며 제작 HOLD입니다. SRC 선택 및 ERC0을 전체 하드웨어 동작 보증으로 해석하지 않습니다.
