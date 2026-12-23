# DDI R2 V10 · KiCad R014 / Capture 017

**[V10 통합 ZIP 다운로드](https://github.com/Gugong0412/currentboard/raw/refs/heads/codex/r2-compact-v2/R2_KiCad014_Capture017_Review_V10.zip)**

**V10 업데이트**　견적용 BOM과 PCB 배치도 5장을 통합했습니다.

- `BOM/RFQ.csv` 품번별 견적표 90종, `BOM/BOM_VENDOR.csv` 실장 348곳, `BOM/DNP.csv` 미실장 23곳
- `PCB_GUIDE/START_HERE.html` 부품 검색과 도면 탭, `PCB_GUIDE/PCB_GUIDE_V10.pdf` A3 인쇄본, `PCB_GUIDE/KiCad/` 독립 도면 5장
- 원회로의 PCB_GUIDE 시트는 이전 헤더 참고도입니다. 최신 배치 협의에는 위 5장을 사용하세요. 실장 22곳의 패턴, C102 임시 랜드와 U900 실제 회로는 확정 전입니다.

압축을 모두 풀고 최상위 START_HERE.html을 여세요. 회로도, P01~P17 해설서, 설계 검토 보고서, PCB 배치 지침, 계산표, 부품표와 데이터시트 PDF 20개가 들어 있습니다. 신규 부품 6종은 DATASHEETS.csv에서 제조사 원문으로 연결됩니다.

V10은 SW100, VBAT EN 보호, MCU 핀 재배치, LDO 보호 다이오드와 부유 전원 변경을 반영한 검토본입니다. V9 펌웨어와 혼용하지 마세요. KiCad ERC 오류 0건, J1311 경고 2건입니다. 실제 Capture 가져오기, PCB 검증과 실측은 남아 있습니다.

---

# DDI R2 V7 · KiCad R014 / Capture 017

**[V7 통합 ZIP 다운로드 · 회로도 + 검토 보고서 + 페이지 해설서 + PCB Drawing Guide + PDF 20개](https://github.com/Gugong0412/currentboard/raw/refs/heads/codex/r2-compact-v2/R2_KiCad014_Capture017_Review_V7.zip)**

압축 해제 후 `START_HERE.html`을 여세요. V7은 Frame SYNC 입력 추가, D1600·D1601 일반형 BAT54FILM 적용, R1304 미실장, 헤더 표기 정정을 반영한 검토본입니다. J1110은 신호와 GND 입력이므로 쇼트하지 마세요. J1111은 전원을 끄고 DUT GPIO 전압과 일치하는 한 쪽만 선택하세요. 제작 전에 SYNC VCCA 최저 1.1 V 조건과 MOSCATO RESET 사양을 확인하세요.

---

# DDI R2 V6 · KiCad R014 / Capture 017

**[V6 페이지별 회로 해설서 ZIP 다운로드](https://github.com/Gugong0412/currentboard/raw/refs/heads/codex/r2-compact-v2/R2_V6_PAGE_GUIDE_KO.zip)**

압축을 풀고 `R2_V6_PAGE_GUIDE_KO.html`을 열면 오프라인에서 P01~P17 회로도와 해설을 함께 보고 부품 번호와 넷 이름을 검색할 수 있습니다.

**[V6 통합 ZIP 다운로드 · 회로도 + 검토보고서 + PCB Drawing Guide + PDF 19개](https://github.com/Gugong0412/currentboard/raw/refs/heads/codex/r2-compact-v2/R2_KiCad014_Capture017_Review_V6.zip)**

전체 압축을 풀고 최상위 `START_HERE.html`을 여세요. Capture 17개 기능 페이지, 계산 147건, R/C 역할 279건과 변경된 헤더 핀맵을 포함했습니다. V5 케이블은 호환되지 않습니다. CIS 17.2 실제 가져오기와 하드웨어 검증은 남아 있습니다.

---

# DDI R2 회로도 V5 · KiCad R014 / Capture 017

**[V5 통합 ZIP 다운로드 · 회로도 + 설계 검토보고서 + PCB Drawing Guide + PDF 19개](https://github.com/Gugong0412/currentboard/raw/refs/heads/codex/r2-compact-v2/R2_KiCad014_Capture017_Review_V5.zip)**

압축 해제 후 최상위 `START_HERE.html`을 여세요. [검토보고서](R2_REVIEW_014_017_V5/REVIEW_KO.md) · [R/C 역할 280건](R2_REVIEW_014_017_V5/RC_PURPOSE.csv) · [제작 전 확인표](R2_REVIEW_014_017_V5/PCB_CHECKLIST.csv) · [자료 폴더](R2_REVIEW_014_017_V5/)

P01~17의 계산 및 설계 근거 147건을 담았습니다. PCB 배치 지침과 상세도는 통합 ZIP의 PCB_DRAWING_GUIDE_KO.html에서 확인하세요. ADuM4160은 Rev D를 동봉하고 Rev E는 원문 링크로 제공합니다.

**[V5 회로도 단독 ZIP 다운로드](https://github.com/Gugong0412/currentboard/raw/refs/heads/codex/r2-compact-v2/R2_COMPACT_014_V5.zip)** · [V5 폴더](R2_COMPACT_014_V5/) · [변경 내역과 외부 VGL 사용법](R2_COMPACT_014_V5/CHANGES_KO.md)

압축을 풀고 V5 폴더의 `START.html`을 여세요. [KiCad](R2_COMPACT_014_V5/KiCad/) · [Capture 17.2 통합 EDIF](R2_COMPACT_014_V5/Capture/R2_COMPACT_017_V5.edf) · [검증 결과](R2_COMPACT_014_V5/checks/summary.json)

V5는 검토용입니다. 실제 Capture 가져오기와 하드웨어 검증은 남아 있습니다. 저장소 최상위의 KiCad, Capture, START.html과 아래 설계 보고서는 V4 기준입니다.

---

# DDI R2 회로도 V4 · KiCad R014 / Capture 017

## Capture P01~P17 설계 검토 보고서

**[회로도·보고서·데이터시트 통합 ZIP 다운로드](https://github.com/Gugong0412/currentboard/raw/refs/heads/codex/r2-compact-v2/R2_KiCad014_Capture017_Review_V4.zip)**

압축을 모두 풀고 `START_HERE.html`을 여세요. 회로도 17페이지, 계산 근거 132건과 PDF 15개가 포함됩니다. ADuM4160은 제조사 링크로 제공합니다.

[보고서 바로 읽기](R2_REVIEW_014_017_V4/REVIEW_KO.md) · [페이지별 계산표](R2_REVIEW_014_017_V4/PAGE_CALCULATIONS.csv) · [제작 전 확인 목록](R2_REVIEW_014_017_V4/OPEN_ITEMS.csv)

## 회로도 단독 자료

**[V4 전체 ZIP 다운로드](https://github.com/Gugong0412/currentboard/raw/refs/heads/codex/r2-compact-v2/R2_Compact_014_017_V4.zip)**

압축을 풀고 START.html을 열면 전체 페이지를 볼 수 있습니다. [P13 회로도](Capture/svg/P13_MOSCATO_I2C.svg)에서 U1310 TCA9517ADGKR과 PD0의 EN 직접 연결을 확인하세요.

- [KiCad 프로젝트](KiCad/DDI_Phase2_2_R2.kicad_pro) · [루트 회로도](KiCad/DDI_Phase2_2_R2.kicad_sch)
- [Capture CIS 17.2 EDIF](Capture/R2_COMPACT_017_V4.edf) · 새 디자인과 캐시로 가져오기, 100 mil 격자
- [변경 내역 및 제작 전 확인 사항](README_KO.txt) · [검증 요약](checks/summary.json) · [ERC](checks/erc.json)
- [미확정 풋프린트](Footprints_open.csv) · [구매 품번 검토](MPN_open.csv)

PCB 설계 상담용입니다. U900은 MOSCATO 자리 표시용입니다. 사내 회로 통합, CIS 가져오기, 부품 선정과 제작 전 검토가 남아 있습니다.

[이전 V2 변경 기록](R014_017_V2_CHANGES_KO.md) · [V2 보관본](https://github.com/Gugong0412/currentboard/tree/9d83c102abde1cecc1432925fe8dba7481726c10)
