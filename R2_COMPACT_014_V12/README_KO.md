# V12 | Capture 17.2 공통 심볼 및 핀 타입 보정

V11 회로와 12채널 구성을 그대로 사용한다. V12는 Capture 변환 버전이다. 사용자 정의 EDIF 라이브러리를 유지하며 별도 OLB는 필요 없다. KiCad, 보드 로고와 헤더 핀맵의 V11 표기는 회로 기준 버전이다. V11_BASE_KO.md는 과거 이력이다.

## V12 업데이트 3 | EDIF Import 확인

1. 기존 DSN은 보존한다. 새 폴더에 압축을 풀고 Capture/R2_COMPACT_017_V12.edf를 새 설계로 Import한다. 이전 DSN을 열면 이번 변경이 반영되지 않는다.
2. Tcl 실행 전에 Import 로그에서 PWR_ 인스턴스 및 P 포트 참조 오류와 Rating 구문 오류를 확인한다. 이번 확인에는 Tcl이 필요 없다.
3. 변환 후 GND, USB_GND, GND_F1, GND_F2가 분리되어 있는지 확인한다. checks/PIN_NETS.csv는 핀별 대조 기준이다. Capture 17.2 실제 Import와 넷리스트 대조는 미검증이다.

기존 4484행의 참조가 4716행의 선언보다 앞섰다. 수정본은 4436행에 선언하고 4644행에서 참조한다. 전원 심볼 287개를 각 페이지의 첫 net 앞에 배치했다. GLOBAL_SYMBOL 및 portRef는 유지했다. R507, R509, R747, R767의 Rating에서 0.1%를 0.1%37%로 인코딩했다. 정격과 저항값은 같다.
정적 검사 결과는 checks/IMPORT_CHECK.json에 있다. 아래 Tcl 안내는 별도 핀 타입 작업용이다. Tcl 파일은 업데이트 2와 동일하다.

## V12 업데이트 2 | Matched 0/323 진단

진단 첫 줄에서 V12.2를 확인한다. Capture가 반환한 이름 끝의 .NORMAL을 제거한 뒤 셀 이름을 비교한다. 영문 O와 숫자 0은 구분한다. NormalView는 접미사 처리 횟수이고 MatchedCell은 대상 심볼 수(92), MatchedPin은 대상 핀 수(323)이다. UnmappedV12에는 보정이 필요 없는 부품도 포함될 수 있다.

기존 V12 DSN을 그대로 열어도 된다. EDIF와 KiCad 회로는 동일하다. 새 ZIP을 별도 폴더에 풀고 Capture 폴더의 diagnose.tcl, normalize.tcl, types.txt를 함께 둔다. 이전 버전과 섞지 않는다.

1. Project Manager에서 V12 .DSN 복사본을 선택한다. View → Command Window를 연다.
2. 아래 한 줄에서 C:/R2/V12를 실제 압축 해제 위치로 바꿔 입력하고 Enter를 누른다. 중괄호와 슬래시를 유지한다.

    source {C:/R2/V12/Capture/diagnose.tcl}

3. 자동으로 check를 실행한다. 회로는 변경하지 않는다. Capture/V12_DIAG.txt를 매번 새로 기록한다. 파일이 생성되지 않으면 Command Window 출력을 확인한다.
4. STOP 또는 Matched 0/323이면 apply와 seeded를 실행하지 않는다. 진단 파일에 회사 경로나 민감 정보가 없는지 확인 후 결과를 전달한다. Capture API error가 나오면 Command Window의 오류 문구도 확인한다.

| 결과 | 확인할 내용 |
|---|---|
| Instance 항목 없음 | 활성 DSN과 페이지 순회 확인 |
| GetName이 비어 있거나 MatchedCell 없음 | 캐시 이름 조회 또는 매칭 확인 |
| MatchedCell 있음, GetNumber가 비어 있음 | 핀 번호 조회 확인 |
| PathSuffix 있음 | API에서 이름 뒤 절대경로가 반환되어 분리 처리함 |
| No unambiguous enum | 아래 기준 핀 절차 참고 |
| Matched 323 / 323 | 대상 확인 완료. Pending은 변경이 필요한 캐시 핀 수 |

Design Cache 화면의 경로 표기만으로 원인을 확정할 수 없다. 이번 버전은 GetName에서 절대경로와 .NORMAL을 분리한다. 323개 전부 매칭되지 않으면 변경하지 않는다.

## 323개가 모두 매칭된 뒤 적용

백업을 확보한 DSN 복사본에서만 진행한다. R100 110k, R1600 2k, R708 1.5k처럼 개별 값이 표시되는지 확인한다. Pending이 0이면 apply를 생략한다. 아래는 한 줄씩 실행한다.

    ::r2v12::run apply
    ::r2v12::run check

Pending 0 확인 후 새 이름으로 저장한다. 다시 열고 check를 반복한다. 보정 전후 동일한 DRC Matrix로 검사한다. 실제 Capture 17.2의 API, 저장 후 유지, 그래픽 표시 및 DRC는 이 패키지에서 검증하지 못했다.

### No unambiguous enum 메시지가 나올 때만

새로 가져온 복사본에서 R1600 핀 1을 Passive, U700 핀 3을 Open Collector로 지정한다. 각각 Edit Part → Edit Pins → Update All을 사용한다. 다른 핀은 그대로 둔다. 두 기준 핀을 정확히 설정한 뒤 아래 명령을 실행한다. seeded는 이 두 핀을 타입 기준으로 읽으므로 설정이 다르면 실행하지 않는다.

    ::r2v12::run seeded
    ::r2v12::run verify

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
