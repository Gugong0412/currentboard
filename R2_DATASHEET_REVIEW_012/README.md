# KiCad012 / Capture015 설계 검토

[보기용 HTML](REVIEW.html) · [GitHub용 보고서](REVIEW_KO.md) · [미해결 항목](OPEN_ITEMS.csv)

1. Datasheet application
2. R·C 및 측정값 계산

회로 변경 없음. 제조 승인 보류 사유와 필요한 증거를 보고서에서 구분했습니다.

[B01~B15 계산 근거 88건](BLOCK_CALCULATIONS.csv) · HTML에서 각 블록의 연결 검토와 계산표를 바로 오갈 수 있습니다. B02·B03 기동 시간은 TPS62130A 식 10에 따라 1.650 ms로 정정했습니다.

## 전체 자료 ZIP

[보고서·데이터시트·참조 회로도 ZIP 다운로드](https://github.com/Gugong0412/currentboard/raw/refs/heads/codex/capture17-all-sheets/R2_DATASHEET_REVIEW_012/R2_REVIEW_012_FULL_PACKAGE.zip)

ZIP 전체를 압축 해제한 후 `START_HERE.html`을 여세요. HTML/Markdown 보고서, 계산 CSV, 검토 근거, 데이터시트 PDF 13개와 TI I²C 풀업 계산 문서 1개, KiCad012 원본·BOM·펌웨어 정의, Capture015 EDIF·SVG·검증 자료를 포함합니다.

ADuM4160 PDF는 제조사 서버 다운로드 시간 초과로 포함하지 못했습니다. 보고서 및 패키지의 `START_HERE_KO.txt`에 공식 데이터시트 링크를 남겼습니다. 나머지 데이터시트와 보고서의 로컬 회로도 링크는 오프라인으로 열 수 있습니다.

파일 무결성: `R2_REVIEW_012_FULL_PACKAGE.zip.sha256` 및 `PACKAGE_VALIDATION.json` 참조. ZIP 내부에는 파일별 SHA-256 목록이 있습니다.
