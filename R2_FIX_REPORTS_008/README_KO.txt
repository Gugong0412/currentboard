R2 008 — VCI SRC 피드백 승인 변경 / 2026-12-06
프로젝트: ../R2_REPAIRED_008/DDI_Phase2_2_R2.kicad_sch
상세 답변: ../feedback/2026-12-06/2차_설계_답변_008.md

R545 DNP / R546 FIT. SRC 목표 약3.0V, 100Ω 션트, CTRL_3V3 입력, C545=100nF 유지.
DIG 기존 SRC 선택 유지. 이전 시트에 남은 REMOTE/DUT 분압 설명 두 줄만 정정.
BOM·계약 동기화. firmware_definitions.json은 설명 정책만 수정, 모든 수치와 C 헤더 유지.
평균은 안정화 확인 이후부터 종료 전까지. 전원 켜기·끄기 제외, 전원이 공급된 슬립↔동작 전환 포함.
DUT VCI 캡은 기억상2.2µF 또는4.7µF로 미확정. ADC/CHARGE 실행 로직 변경 없음.

007 원본65파일 해시 보존, 전체 핀-넷 동일, 새 네이티브 실장 상태 확인.
KiCad10.0.7 새 넷리스트/ERC: 8437개 검사 오류0, 36시트 위반0.
12채널·VGL polling·MOSCATO 제외 유지. 실측/제작 HOLD 유지.
프로젝트 내 기존 README/R2_VALIDATION_STATUS.json은 과거 이력이며 최신 검증은 이 보고서 및 native/verification_summary.json 기준.
기존 웹/HTML은006 기준. 이번 회로와 답변은 codex/r2-schematic-verified에 게시.
