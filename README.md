# R2 축소 회로도 V2

**[회로 변경 내역과 페이지별 검토 목록](R014_017_V2_CHANGES_KO.md)** · R013 → R014 / Capture 016 → 017

**[전체 ZIP 다운로드](https://github.com/Gugong0412/currentboard/raw/refs/heads/codex/r2-compact-v2/R2_Compact_014_017_V2.zip)** · 압축을 모두 풀고 `START.html`을 열면 시트별로 볼 수 있습니다.

| 목적 | 파일 및 사용법 |
| --- | --- |
| Capture CIS 17.2 | [EDIF](Capture/R2_COMPACT_017_V2.edf)를 새 디자인과 새 캐시로 한 번 가져옵니다. 그리드는 0.100 inch입니다. |
| KiCad R014 | [프로젝트](KiCad/DDI_Phase2_2_R2.kicad_pro)를 열고 루트 회로도를 선택합니다. |
| NC 위치 확인 | [P09 VGL 미리보기](Capture/svg/P09_VGL.svg) · [핀별 좌표](checks/nc.csv) |
| 검증 결과 | [요약](checks/summary.json) · [ERC](checks/erc.json) |

원본 대비 가로·세로 약 64%로 배치하고 저항과 커패시터 기호 264개를 줄였습니다. 부품 452개와 핀 1,268개의 연결은 유지했으며 KiCad ERC 위반은 0건입니다.

NC 33곳의 X는 핀 끝에 맞춘 심볼 그래픽입니다. Capture의 No Connect 속성과 17.2 실제 가져오기는 별도 확인이 필요합니다. MOSCATO 실물 포트와 풋프린트 검토도 남아 있습니다.

[기존 설계 및 작업 이력](https://github.com/Gugong0412/currentboard/tree/3c2a7ce70c123022173290569806c7345d68d710)
