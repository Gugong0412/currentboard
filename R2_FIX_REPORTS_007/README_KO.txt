R2 007 — DIG SRC 피드백 변경 / 2026-12-06
열기: ../R2_REPAIRED_007/DDI_Phase2_2_R2.kicad_sch
원본 006의 65개 파일 해시 보존. 지정 브랜치 ea985ff 기준.
수정 회로는 B5_DIG.kicad_sch 하나. R505 미실장(dnp yes), R506 실장(dnp no). Value, Population, BOM, 연결 계약 동기화.
1.24V 설정 및 20Ω 션트 유지. 배선은 동일하며 실장 선택만 변경.
3mA에서 션트 강하60mV, DUT 명목1.18V. 허용100mV에는 전원 공차·배선·과도 응답도 포함해 실측 확인 필요.
분압 전류가 션트를 통과하지 않지만 기타 입력 누설·오프셋·PCB 누설은 별도 검증 필요.

슬립0: 전원 공급 상태에서 DUT 소비가 거의0이라는 뜻. 전원OFF나 소프트웨어 영점 강제 처리가 아님. 펌웨어 변경 없음.
VCI 15mV, VDDI 10mV, AVDDH2 S/O 약21mV 강하 허용 의견 기록. 이번에는 DIG만 변경.
12채널·VGL polling 및 MOSCATO 자리표시 유지. MOSCATO 내부는 사용자 직접 작성 대상으로 제외.

KiCad10.0.7 신규 넷리스트·ERC: 8437검사 오류0, 36시트 위반0. native/verification_summary.json 참조.
change_audit.json에 원본 해시 및 실장·연결 대조 기록. 실측·제작 HOLD 유지.
작업 복사본의 기존 README/R2_VALIDATION_STATUS.json은 과거 이력으로 보존. 이번 결과는 이 보고서 기준.
기존 웹 해설서는006 기준으로 유지. 사용자 요청으로 codex/r2-schematic-verified 브랜치에 회로·보고서·피드백 답변을 게시합니다. GitHub Pages와 기존 HTML은 변경하지 않습니다.
