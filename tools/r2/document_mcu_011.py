"""Document all MCU physical pins directly from the verified native netlist."""
import csv, json, re, xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'R2_REPAIRED_011'
def main():
 x=ET.parse(ROOT/'R2_FIX_REPORTS_011/native/verified_netlist.xml').getroot()
 meaning={
 1:('전원','백업 도메인 전원. 별도 배터리 대신 CTRL_3V3 연결'),
 2:('입력','CTRL 3.3V 전원 정상 여부'),3:('입력','AUX 5V 전원 정상 여부'),4:('입력','입력 전원 고장 알림, Low 활성'),
 5:('클록 입력','외부 크리스털 입력'),6:('클록 출력','외부 크리스털 출력'),7:('리셋','MCU 리셋, Low 활성'),
 8:('접지','아날로그 접지'),9:('전원','아날로그 전원'),10:('입력','DIG INA228 ALERT, Low 활성'),
 11:('출력','VBAT 전원 활성화'),12:('출력','DIG 전원 활성화'),13:('출력','VDDI 공통 전원 활성화'),14:('출력','VCI 전원 활성화'),
 15:('출력','VDDIO 1.2V 전원 활성화'),16:('출력','SYS 1.8V 전원 활성화'),17:('출력','MOSCATO 활성화 제어. MOSCATO 내부 회로는 별도 설계 범위'),
 18:('출력','DDI 리셋 제어, Low 활성'),19:('출력','USB 연결 제어'),20:('입력','VBAT 전원 정상 여부'),
 21:('I²C','I2C2 클록, 절연측 VGL 측정 통신'),22:('I²C','I2C2 데이터, 절연측 VGL 측정 통신'),
 23:('접지','디지털 접지'),24:('전원','디지털 전원'),25:('입력','DIG 전원 정상 여부'),26:('입력','VDDI 전원 정상 여부'),
 27:('입력','VCI 전원 정상 여부'),28:('입력','VDDIO 1.2V 전원 정상 여부'),29:('입력','SYS 1.8V 전원 정상 여부'),
 30:('입력','VDDI INA228 ALERT, Low 활성'),31:('입력','VCI INA228 ALERT, Low 활성'),32:('USB','USB D−'),33:('USB','USB D+'),
 34:('디버그','SWD 데이터, 펌웨어 다운로드/디버깅'),35:('접지','디지털 접지'),36:('전원','별도 I/O 전원 VDDIO2'),
 37:('디버그','SWD 클록, 펌웨어 다운로드/디버깅'),38:('입력','AVDDH1 INA228 ALERT, Low 활성'),
 39:('입력','AVDDH2 S/O INA228 ALERT, Low 활성'),40:('입력','VGH1 INA228 ALERT, Low 활성'),41:('출력','상태 LED 제어'),
 42:('I²C','I2C1 클록, 비절연측 측정 통신'),43:('I²C','I2C1 데이터, 비절연측 측정 통신'),
 44:('입력','부팅 모드 선택'),45:('출력','오류 LED 제어'),46:('예비','예비 GPIO. 최종 기능 미배정'),47:('접지','디지털 접지'),48:('전원','디지털 전원')}
 rows=[]
 for net in x.findall('./nets/net'):
  for n in net.findall('node'):
   if n.get('ref')!='U1100':continue
   num=int(n.get('pin'));direction,desc=meaning[num]
   rows.append(dict(Pin=num,MCU_Pin=re.sub(r'_\d+$','',n.get('pinfunction')),Net=net.get('name'),Use=direction,Description=desc))
 rows.sort(key=lambda r:r['Pin']);assert [r['Pin'] for r in rows]==list(range(1,49))
 before=ET.parse(ROOT/'R2_FIX_REPORTS_010/native/verified_netlist.xml').getroot()
 def nets(tree):return {(n.get('ref'),n.get('pin')):net.get('name') for net in tree.findall('./nets/net') for n in net.findall('node')}
 assert nets(x)==nets(before),'Unexpected physical connection change'
 with (OUT/'MCU_PIN_MAP.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 table='\n'.join('|'+ '|'.join(str(r[k]) for k in r)+'|' for r in rows)
 doc='''# MCU 핀 연결·용도 — KiCad R2-011

U1100: STM32F072CBT6 / LQFP48. KiCad R2-011의 새 native 넷리스트에서 48핀 전부 추출했습니다. 010과 MCU 배선은 동일합니다.
원본: [검증 넷리스트](../R2_FIX_REPORTS_011/native/verified_netlist.xml). [엑셀용 CSV](MCU_PIN_MAP.csv).

표의 방향은 MCU 기준 설계 용도입니다. 실제 GPIO 모드·AF 번호·속도·풀업·초기값·인터럽트 설정이 실행 펌웨어에 구현됐다는 의미는 아닙니다.
각 핀 이름의 마지막 숫자는 KiCad 심볼의 물리 핀 번호 접미사이므로 표에서는 제거했습니다.

## 전체 48핀

|물리 핀|MCU 핀|연결 넷|용도 구분|설명|
|---|---|---|---|---|
'''+table+'''

## PG, ALERT, polling, charge 구분

- PG: 전원 IC가 출력 전압의 정상 여부를 알리는 상태 신호입니다. PG 입력 8개는 PC13, PC14, PB2, PB12~PB15, PA8입니다.
- ALERT: INA228의 설정된 조건을 알리는 별도 신호입니다. MCU 연결 6개는 PA0, PA9, PA10, PA15, PB3, PB4입니다. 어떤 조건을 사용할지는 INA228 레지스터와 펌웨어 설정에 달려 있습니다.
- Polling: MCU가 주기적으로 I²C를 읽는 방식입니다. ALERT가 있는 채널도 polling할 수 있습니다. VGL만 사용하는 특별한 전류 측정 알고리즘이 아닙니다.
- Charge: 누적 전하량 차이로 평균 전류를 구하는 방법입니다. Iavg = ΔQ / Δt. 읽는 방식(polling/이벤트 알림)과 계산 방식(charge)은 별개입니다.
- 의도한 평균 구간은 전원 안정화 이후부터 종료 전까지이며, 켜짐/꺼짐 과정은 제외하고 전원이 유지되는 슬립/동작 전환은 포함합니다. 슬립 전류를 임의로 0으로 강제하지 않습니다.
- 전체 채널 charge 기반 계산과 읽기 주기는 실행 펌웨어에서 구현·검증해야 합니다. 현재 정의 파일만으로 구현 완료를 판단하지 않습니다.

|채널|I²C 버스|MCU에 별도 ALERT 연결|
|---|---|---|
|DIG, VDDI, VCI, AVDDH1, AVDDH2 S/O, VGH1|I2C1|있음|
|AVDDH2 GM, VGH2, VDDI LPDP, VDDI OSC|I2C1|없음|
|VGL1, VGL2|I2C2, 절연 경유|없음|

I²C는 풀업을 사용하는 버스이며 SDA는 양방향입니다. SCL도 클록 스트레칭 등 버스 조건을 고려해야 하므로 단순 push-pull GPIO 출력으로 취급하지 않습니다.
ALERT/PG 신호를 전원 EN과 혼동하지 않습니다. EN은 MCU 출력이며 PG/ALERT는 MCU 입력 용도입니다.

## 회로도 위치

- [MCU 코어·GPIO](svg/DDI_Phase2_2_R2-B11_CORE.svg)
- [MCU 전원](svg/DDI_Phase2_2_R2-B11_POWER.svg)
- [크리스털](svg/DDI_Phase2_2_R2-B11_CLOCK.svg)
- [SWD·리셋·부트](svg/DDI_Phase2_2_R2-B11_DEBUG.svg)
- Capture014: P10_MCU. [전체 파일·사용법](../R2_CAPTURE_SRC_014/README_KO.md)

## 이번 변경과 한계

VCI만 R545 DNP/R546 FIT로 바꿔 SRC 피드백으로 선택했습니다. DIG5Ω SRC, VDDI SRC는 유지합니다.
MCU 핀 배정과 12채널은 변경하지 않았습니다. 부품 MPN/풋프린트 미확정, 실제 MCU 통신/펌웨어/PCB 검증 등 기존 제작 보류 항목은 그대로입니다.
'''
 (OUT/'MCU_PIN_GUIDE_KO.md').write_text(doc,encoding='utf-8')
 fw=json.loads((OUT/'firmware_definitions.json').read_text(encoding='utf-8'))
 assert all(c['bus']==(2 if c['rail'].startswith('VGL') else 1) for c in fw['channels'])
 print('48 MCU pins documented; all native pin connections match010; channel buses confirmed')
if __name__=='__main__':main()
