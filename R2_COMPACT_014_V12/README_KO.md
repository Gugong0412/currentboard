# V12 | Capture 17.2 공통 심볼 및 핀 타입 보정

V11 회로와 12채널 구성을 그대로 사용한다. V12는 Capture 변환 버전이다. 사용자 정의 EDIF 라이브러리를 유지하며 별도 OLB는 필요 없다. KiCad, 보드 로고와 헤더 핀맵의 V11 표기는 회로 기준 버전이다. V11_BASE_KO.md는 과거 이력이다.

## 회사 PC에서 적용

1. 압축을 새 폴더에 풀고 Capture/R2_COMPACT_017_V12.edf를 새 설계로 가져온다. 기존 DSN과 캐시를 덮어쓰지 않는다. 가져온 직후 DSN을 백업하고 복사본을 활성화한다.
2. R1600과 R1601의 캐시 이름이 V12_R_01인지 확인한다. R100 110k, R1600 2k, R708 1.5k처럼 공통 심볼의 개별 값 표시도 확인한다. 값이 R 또는 C로만 표시되거나 INS 번호로 보이면 가져온 속성을 점검한 후 진행한다.
3. EDIF의 INOUT/OUTPUT만으로 Passive/Open Collector가 보장되지 않는다. Capture Command Window에서 아래 명령을 한 줄씩 실행한다. 실제 압축 해제 경로를 사용하고 types.txt는 Tcl과 같은 폴더에 둔다.

~~~tcl
source {C:/R2/V12/Capture/normalize.tcl}
::r2v12::run check
~~~

4. Matched 323과 Pending 수가 나오면 다음을 실행한다. 일치하지 않으면 중단한다. 스크립트는 캐시 이름과 핀 번호를 모두 대조하며 DSN을 저장하지 않는다.

~~~tcl
::r2v12::run apply
::r2v12::run check
~~~

5. Pending 0 확인 후 새 이름으로 저장한다. 다시 열고 check를 반복한다. 보정 전후 동일한 DRC Matrix로 검사한다. 실제 Capture 17.2의 API, 저장 후 유지, 그래픽 표시 및 DRC는 이 패키지에서 검증하지 못했다.

### No unambiguous enum 메시지가 나올 때만

새로 가져온 복사본에서 R1600 핀 1을 Passive, U700 핀 3을 Open Collector로 지정한다. 각각 Edit Part → Edit Pins → Update All을 사용한다. 다른 핀은 그대로 둔다. 두 기준 핀을 정확히 설정한 뒤 아래 명령을 실행한다. seeded는 이 두 핀을 타입 기준으로 읽으므로 설정이 다르면 실행하지 않는다.

~~~tcl
::r2v12::run seeded
::r2v12::run verify
~~~

저장 후 다시 열어 verify를 반복한다. verify는 두 기준 핀과의 일치 여부만 검사하므로 기준 핀은 직접 확인한다.

### API 또는 캐시 이름이 맞지 않는 경우

저장하지 않고 백업으로 돌아간다. checks/UPDATE_ALL.csv에서 Example 부품을 열어 지정된 핀 번호만 변경하고 Update All을 사용한다. 같은 셀에 두 행이 있으면 두 종류 모두 적용한다. R1600의 두 핀 변경은 같은 심볼의 58개에 적용된다. V12_U_21은 U720과 U750의 3번만 Open Collector로 설정한다. 4번 SDA는 Bidirectional을 유지한다. 회사 공용 라이브러리는 수정하지 않는다.

## 대조 결과와 범위

- 부품 406개를 98개 정의로 구성했다. 저항 150개는 17종, 커패시터 134개는 8종이다. 핀 상대 좌표와 번호, 이름 및 타입이 일치하는 경우에만 묶었다. 공통 심볼의 도형과 글자 위치는 대표 부품을 사용해 일부 달라질 수 있다. Capture SVG 대신 기존 KiCad SVG를 회로 참고용으로 제공한다.
- V11 대비 EDIF 17개 하위 페이지와 루트, 1,233핀의 절대 접점, 배선, 계층 포트, 부품별 속성 차이 0건. checks/PART_MAP.csv는 심볼 원점 보정량과 대표 부품을 보여 준다.
- KiCad에서 passive인 895핀과 open_collector인 24핀을 대상으로 한다. 92개 캐시 심볼의 323핀에 해당한다. 일부 IC에 원래 지정된 passive도 포함한다. 기능을 새로 판정하지 않았다. 전원 입력 및 출력은 기존 EDIF 방향을 유지하며 NC와 양방향 핀도 변경하지 않는다.
- checks/PIN_TYPES.csv는 적용 목표이며 실제 Capture 결과가 아니다. PIN_NETS.csv 및 PORT_DIRECTION.csv는 V11 기준이다. Tcl 모의 시험으로 전체 매칭, 적용 후 재실행, 기준 핀 대체 경로, 누락 시 중단을 확인했다.
- R1600.1과 U750.3 경고, ORCAP-1628 재발 여부, ORCAP-1829 잔여 항목 및 신규 경고를 확인한다. 실제 넷리스트를 PIN_NETS.csv와 비교한 뒤 제작 검토에 사용한다.
- 캐시 핀 편집 참고 https://community.cadence.com/cadence_technology_forums/pcb-design/f/allegro-x-capture-cis/58258/problem-with-tcl-code-to-change-pintype-on-symbol-within-a-schematic
