# DDI Current Board · R2 최종 작업본

검증된 **12채널** 회로도와 전원·측정·ALERT 연결을 모은 브랜치입니다. 현재 회로 기준은 `R2_REPAIRED_012`이며 VGL1·2는 절연 I2C3 polling을 유지합니다.

## 최신본 — KiCad012 / Capture015

**STM32G0B1CBT6로 교체해 I²C3개를 분리**했습니다. I2C1=일반INA22810개, I2C2=MOSCATO1.8V변환·MCU/외부선택헤더, I2C3=절연VGL1·2 polling. **DDI RESET 삭제**, MCU자체NRST는유지합니다. DIG5Ω/VCI/VDDI SRC피드백과12채널유지, 원본011/014보존.

[KiCad012 ZIP](R2_KiCad_MCU3_012.zip) · [Capture015 ZIP](R2_Capture17_MCU3_015.zip) · [전체 EDIF](R2_CAPTURE_MCU_015/R2_ALL_MCU_015.edf) · [사용법](R2_CAPTURE_MCU_015/README_KO.md) · [014/015 비교](R2_CAPTURE_MCU_015/COMPARE.html) · [MCU 핀·점퍼 안내](R2_REPAIRED_012/MCU_PIN_GUIDE_KO.md) · [SVG37페이지](R2_REPAIRED_012/svg) · [변경·검증보고서](R2_FIX_REPORTS_012/README_KO.md)

KiCad 새넷리스트8,599항목 통과/ERC0. Capture385부품·1,058핀·14페이지·100mil대조통과. 실제Capture17.2/PCB/실물은미검증이며 **새MCU 실행펌웨어는이식필요, 제작HOLD 유지**.

## 이전본 — KiCad011 / Capture014

VCI를 **SRC 피드백(R545 DNP / R546 FIT)**으로 변경했습니다. DIG5Ω SRC와 VDDI SRC 유지. MCU48핀 용도 문서와 CSV, KiCad 전체36페이지 SVG를 포함합니다. 기존010/013은 보존했습니다.

[MCU 핀 설명](R2_REPAIRED_011/MCU_PIN_GUIDE_KO.md) · [MCU CSV](R2_REPAIRED_011/MCU_PIN_MAP.csv) · [KiCad011 ZIP](R2_KiCad_SRC_011.zip) · [SVG](R2_REPAIRED_011/svg) · [Capture014 ZIP](R2_Capture17_SRC_014.zip) · [사용법](R2_CAPTURE_SRC_014/README_KO.md) · [검증 보고서](R2_FIX_REPORTS_011/README_KO.md)

새 넷리스트8,437항목 통과/ERC0. Capture 연결·실장경로·100mil 검증 통과. 실제 Capture17.2 import 및 하드웨어 검증은 별도이며 R507 구매품 미확정/제작HOLD는 유지합니다.

## 이전본 — KiCad010 / Capture013

DIG만 **5Ω + SRC 피드백**으로 변경했습니다(R5075Ω, R505 DNP/R506 FIT). VCI DUT와 VDDI SRC는 유지합니다. 12채널과100mil/개별핀/접지심볼 표현을 보존했습니다.

[Capture013 ZIP](R2_Capture17_SRC5_013.zip) · [사용법](R2_CAPTURE_SRC5_013/README_KO.md) · [KiCad010 ZIP](R2_KiCad_SRC5_010.zip) · [변경·검증 보고서](R2_FIX_REPORTS_010/README_KO.md) · [012/013 비교](R2_CAPTURE_SRC5_013/COMPARE.html)

새 넷리스트 대조8,437항목 통과/ERC0건. Capture379부품·1,035핀 대조 통과. **R507의 정확한5Ω 구매품은TBD이며 기존20Ω MPN은 제거했습니다.** 구매품·실제PCB·Capture import 검증 전 제작HOLD입니다. DIG 환산정의는5Ω에 맞췄고 기존잠정100µA ALERT기준은 유지했습니다.

## 이전본 — KiCad009 / Capture012

DIG·VCI는 DUT 피드백으로 정정했고, VDDI는 사용자 결정대로 SRC 피드백을 유지합니다. DIG R505 FIT/R506 DNP, VCI R545 FIT/R546 DNP, VDDI R526 FIT/R525 DNP입니다. 아래007/008 설명은 당시 이력이며 현재 선택은009가 우선합니다.

[Capture012 ZIP](R2_Capture17_DUT_012.zip) · [사용법](R2_CAPTURE_DUT_012/README_KO.md) · [변경·검증 보고서](R2_FIX_REPORTS_009/README_KO.md) · [KiCad009 ZIP](R2_KiCad_DUT_009.zip) · [KiCad009 안내](R2_REPAIRED_009/README_R009_KO.md) · [011/012 비교](R2_CAPTURE_DUT_012/COMPARE.html)

KiCad 새 넷리스트 대조8,437항목 통과/ERC0건. Capture379부품·1,035핀 대조 통과. 100mil·개별핀·12채널 유지. 실제 Capture import/DRC 및 DUT 피드백 안정성은 미검증이며 제작HOLD입니다.

## 이전 통합 회로도 — 005 (변경 이력)

**실제 페이지 통합 적용: 기존 36페이지 → 기능별 12페이지 + 최상위 1장.** 전원·션트·측정부와 관련 외장 부품을 연결 배치했습니다. 이전 004는 Value 표시 수정본이며 페이지 통합본은 아래 005입니다.

[다운로드 ZIP](R2_Capture17_Consolidated_005.zip) · [사용법·페이지 구성·검증](R2_CAPTURE_CONSOLIDATED_005/README.md) · [전체 통합 EDIF](R2_CAPTURE_CONSOLIDATED_005/R2_ALL_CONSOLIDATED.edf) · [비교 HTML](R2_CAPTURE_CONSOLIDATED_005/COMPARE.html)

전체 EDIF 하나로 가져옵니다. 379개 부품·1,035개 핀·부품 값·12채널 구조를 보존하고 원본 넷리스트와 대조했습니다. 005의 실제 Capture 가져오기/DSN DRC는 확인 전입니다.

## 2026-12-06 2차 승인 변경 — 008

**VCI SRC 피드백: R545 DNP / R546 FIT**, SRC 설정 약3.0V 유지. 평균 구간은 전원 안정화 이후~종료 전이며 전원 켜기·끄기를 제외합니다. 구간 내 슬립↔동작은 포함합니다. DUT VCI 캡은2.2µF 또는4.7µF로 미확정이며 C545는 유지했습니다.

[2차 설계 답변](feedback/2026-12-06/2차_설계_답변_008.md) · [008 검증](R2_FIX_REPORTS_008/native/verification_summary.json)

DIG의 실제 SRC 구성과 불일치하던 설명 문구도 정정했습니다. ADC 수치 설정과 실행 펌웨어는 변경하지 않았습니다.

## 2026-12-06 1차 승인 변경 — 007

DIG를 SRC 피드백으로 변경했습니다: **R505 DNP / R506 FIT**, SRC 목표 **1.24V** 유지. 슬립0은 전원 공급 상태의 거의0 소비전류를 뜻합니다. 12채널·VGL polling·다른 회로는 유지합니다. MOSCATO 내부는 사용자 직접 작성 대상으로 이번 범위에서 제외했습니다.

**[피드백 원문과 설계 답변](feedback/README.md)** · [007 변경 기록](R2_FIX_REPORTS_007/README_KO.txt)

아래 기존 HTML/웹 해설과 블록도는 **006 기준**이며 DIG의 새 실장 상태를 아직 반영하지 않았습니다. 최신 회로는011 프로젝트와 피드백 답변을 기준으로 확인하세요.

## 먼저 열기

| 목적 | 파일 |
|---|---|
| B1~B15 탭형 회로 해설서 | [ALL_BLOCKS_GUIDE.html](R2_BLOCK_GUIDE/ALL_BLOCKS_GUIDE.html) |
| 인터랙티브 HTML 블록도 | [R2_INTERACTIVE_DIAGRAM.html](R2_FIX_REPORTS_006/R2_INTERACTIVE_DIAGRAM.html) |
| GitHub에서 바로 보는 블록도 | [BLOCK_DIAGRAM.md](R2_FIX_REPORTS_006/BLOCK_DIAGRAM.md) |
| 최종 KiCad 프로젝트 | [DDI_Phase2_2_R2.kicad_pro](R2_REPAIRED_011/DDI_Phase2_2_R2.kicad_pro) |
| BOM | [BOM.csv](R2_REPAIRED_011/BOM.csv) |
| 최종 검증 증거 | [verification_summary.json](R2_FIX_REPORTS_011/native/verification_summary.json) |
| 변경 이력·정리 기록 | [history/README.md](history/README.md) |

**HTML 사용:** 다운로드한 파일을 브라우저에서 여세요. 서버·외부 라이브러리 없이 작동합니다. GitHub 파일 화면은 HTML을 실행하지 않습니다. 전원/채널/통신 탭, 채널별 상세, 확대·축소, 인쇄 기능을 제공합니다.

## 현재 상태

- 2026-12-06: DIG SRC 피드백 승인 변경. 007 새 넷리스트·ERC 및 BOM/계약/펌웨어 검사 통과. [검증 결과](R2_FIX_REPORTS_007/native/verification_summary.json).

- 2026-10-20: R525 Value `0R [DNP]`, R526 Value `0R`로 실장 상태와 표시 일치. 배선·BOM·펌웨어 변경 없음.
- KiCad **10.0.7**, **8,437개 검사 통과**, ERC **36시트 오류·경고 0건**.
- 실제 부품 379개, 명명 넷 181개, NC 19핀, copper bridge 선언 25개.
- AVDDH2 S/O ALERT → MCU PB3, VGH1 ALERT → PB4 연결 복구.
- MCU 직접 ALERT 6채널. VGL1·2를 포함한 나머지 6채널은 전용 ALERT MCU 연결 없이 I2C polling 구성.
- 승인된 12채널·고정 션트·공통 공급원 분기·절연 도메인 유지.
- 기존 ERC 비활성 규칙을 유지한 결과입니다. 실측·PCB DRC·정확도·제작 승인은 미완료이며 **제작 HOLD**입니다.

`R2_REPAIRED_008`은 이번 새 검증 입력과 바이트 동일합니다. 이전007 원본도 보존했습니다. 기존 `R2_REPAIRED_006` 원본65파일도 그대로 보존했습니다. 이전 원본 `R2_REPAIRED_005`와 검증 기록도 그대로 보존했습니다. 그 안의 이전 README 및 `R2_VALIDATION_STATUS.json`은 초안 생성 시점 기록이며 현재 상태는 위 최종 검증 증거를 따릅니다.

## 재검증·HTML 재생성

Python 3.10 이상과 KiCad CLI 10.0.7을 사용합니다. `kicad-cli`를 PATH에 등록하고 전역 footprint 테이블 및 `KICAD10_FOOTPRINT_DIR`를 설정하세요. work/out에는 존재하지 않는 새 폴더를 지정합니다.

```text
python tools/r2/verify_r2_directory.py --project R2_REPAIRED_008 --work R2_VERIFY_WORK_NEW --out R2_LOCAL_CHECK_NEW --expected-kicad 10.0.7
python R2_FIX_REPORTS_006/build_explorer.py
```

HTML은 최종 네이티브 넷리스트와 펌웨어 정의에서 생성하며 `explorer-template.html`이 편집 원본입니다. Playwright와 Edge가 설치된 환경에서는 `node R2_FIX_REPORTS_006/check_explorer.cjs`로 UI 동작을 검사합니다. `PLAYWRIGHT_MODULE`, `BROWSER_CHANNEL`로 설치 경로와 브라우저를 지정할 수 있습니다.

## 정리 원칙

최종 프로젝트·검증 증거·HTML과 도구를 유지하고, 요구사항·변경 기록·과거 검증 요약은 `history/`에 모았습니다. 구버전 설계 HTML, 중복 KiCad 프로젝트와 중간 넷리스트는 현재 브랜치에서 제거했습니다. 로컬 원본은 유지했고 제거 전 전체 자료는 커밋 `3569bfe`에서 복구할 수 있습니다. `main`과 Git 이력은 변경하지 않았습니다.
