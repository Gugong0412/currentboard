R013 → Capture 016  |  Allegro Design Entry CIS 17.2
1. 압축을 모두 풀고 기존 DSN과 캐시가 없는 새 작업 폴더를 준비합니다.
2. File > Import에서 EDIF를 선택하고 R2_ALL_MCU_016.edf 한 파일만 가져옵니다.
3. 최소 핀 간격 0.100 inch 기준으로 배율을 유지합니다. 편집 그리드 1/1과 Snap을 확인합니다.
4. ROOT와 P01~P13을 reference/after 도면과 비교합니다. P01의 U200 다중 핀, NC 표시, P03~05의 SRC 선택과 부품값을 확인합니다.
5. DRC 실행 후 실제 핀 연결을 checks/PHYSICAL_PIN_NETS.csv와 비교합니다. 가져오기 후 별도 DSN으로 저장하세요.

원본 대조는 EDIF 정적 검사까지 수행했습니다. CIS 17.2에서 직접 열어본 결과는 아직 없습니다.
38번 배치 가이드는 KiCad 전용입니다. P13은 MOSCATO 제어 인터페이스이며 내부 회로는 별도 작성 대상입니다.
