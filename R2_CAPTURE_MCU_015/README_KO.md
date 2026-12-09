# Capture015 — MCU 3개 I²C / MOSCATO 선택 / DDI RESET 삭제

**R2_ALL_MCU_015.edf** 하나를 새 Capture/Allegro Design Entry CIS17.2 프로젝트로 import합니다. 기존014 캐시와 섞지 마세요. 기능별13페이지 + ROOT1장, 총14페이지입니다.

- P10 MCU: STM32G0B1CBT6와 전원/VREF/SWD/BOOT 변경. 기존 BOOT0 점퍼 제거. MCU 자체 리셋 유지.
- P13 추가: TCA9406 3.3→1.8V, MCU/외부/대상 헤더3개. 각 헤더1=SDA,2=GND,3=SCL. J1312를 J1310 또는 J1311 한쪽에만 연결.
- P06/P12: DDI RESET 삭제, U1300 미사용입력 GND/출력 NC, J1400.11 NC.
- P07: MOSCATO 기능 포트 SDA/SCL 추가. 실제 IC 패드번호는 회사 회로도와 매핑해야 함.
- P09: VGL 버스명 I2C3로 변경, polling 유지. 다른 측정채널/전원과 기존 레이아웃은 유지.

부품·핀·배선·라벨 연결좌표100mil(0.100inch). 저항 지그재그, Value 기본표시, 개별핀, 실제 전원심볼 GND/GND_F/USB_GND를 유지합니다. PWR_RTN은 배선과넷이름만 사용하며 GND와 합치지 않습니다.

## Import / 검토

1. 최소 pin-to-pin spacing을0.100inch로 import하고 별도 축소를 적용하지 않습니다.
2. 페이지가 잘리면 Page Size를 생성된 도면크기 이상 Custom으로 설정합니다. Grid Reference Width는 편집격자가 아닙니다.
3. 편집 Schematic Page Editor grid는1/1, Pointer snap to grid를 켭니다.
4. P10 MCU 전원핀/핀17·18·22·23·45·46, P13 모든헤더, P12 J1400.11과 P06 U1300.3/6를 확인합니다.
5. 회사 PC에서 DSN DRC와 내보낸 넷리스트를 확인합니다. **실제 Capture17.2 import는 여기서 실행하지 않았습니다.** NC X는 그래픽이며 Capture의 Is No Connect 속성은 별도 확인해야 합니다.

`COMPARE.html`에서014/015를 같은 탭으로 비교합니다. P13은 새 페이지입니다. `reference/after/`는 EDIF를 렌더링한 SVG이며 실제 Capture 화면은 아닙니다. `source_symbols/`는 생성 중 사용한 개별 KiCad페이지 심볼 자료입니다. 가져올 전체파일은 최상위 R2_ALL_MCU_015.edf입니다.

## 검증

새 KiCad012 넷리스트의385개 부품/1,058핀/12개 INA228을 통합EDIF와 대조했습니다. 각 페이지의 도형 배선 접속, 계층연결,100mil 좌표,Value/MPN/실장속성을 검사했습니다. 원본011/014는 보존합니다.

펌웨어 이식·실제 케이블1MHz·PCB/실물 시험은 미완료입니다. R5075Ω 구매품·MOSCATO 실제패드·헤더MPN 등 미확정항목은 그대로 제작HOLD입니다. 세부 핀표/전원/BOOT설명은 [MCU 핀 안내](../R2_REPAIRED_012/MCU_PIN_GUIDE_KO.md)를 참고하세요.
