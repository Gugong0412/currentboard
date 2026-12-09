# KiCad R012 — 3개 I²C / MOSCATO 1.8V / DDI RESET 삭제

`DDI_Phase2_2_R2.kicad_pro`를 열고 최상위 회로도를 엽니다. 기존011을 보존한 새 작업본이며, 이 안내가 폴더 안의 이전 R009~R011 기록보다 우선합니다.

- U1100: STM32G0B1CBT6(GP LQFP48, N 접미사 없음). MCU 전원·VREF·SWD/BOOT배선 재구성.
- I2C1=일반 INA228 10개, I2C2=MOSCATO 1.8V 변환/선택 헤더, I2C3=절연 VGL1·2 polling.
- DDI RESET 경로 삭제. J1400.11 NC. MCU 자체 NRST 유지.
- 12개 측정 채널, DIG5Ω SRC / VCI100Ω SRC / VDDI20Ω SRC 유지.
- `MCU_PIN_GUIDE_KO.md`, `MCU_PIN_MAP.csv`에서 핀·헤더 사용법 확인. `svg/`에 전체37페이지.
- 새 KiCad10.0.7 넷리스트·ERC 결과는 `../R2_FIX_REPORTS_012/native/`. Capture는 `../R2_CAPTURE_MCU_015/`.

ERC0은 동작 보증이 아닙니다. MOSCATO 실제 패드 매핑, R507 정확한5Ω 구매품, 헤더 MPN, PCB배치/DRC 및 펌웨어/실물 시험 전 제작HOLD입니다. 새 MCU용 실행 펌웨어는 아직 구현하지 않았습니다.
