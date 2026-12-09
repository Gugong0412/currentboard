"""Rebind verified 011 layout to fresh R009 native properties and verify it."""
import copy,csv,json,shutil,zipfile,xml.etree.ElementTree as ET
from build_capture_integrated import read,dump,flatten,props_edif,Quoted
from export_capture_all import ROOT,children,one,identifier,readable,safe,checksum,quoted
from build_input_aux_grid_test import decode
import build_input_aux_grid_test as gridlib
from build_capture_final_008 import page_model
from build_capture_grid_010 import assert_grid,assert_root_grid
from render_capture_reference import Renderer
from build_dut_feedback_009 import SELECTION
SRC=ROOT/'R2_CAPTURE_PINS_011';OUT=ROOT/'R2_CAPTURE_DUT_012'
def csvrows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def jwrite(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def cwrite(p,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    gridlib.GRID=100
    for d in ['edif','checks','reference/before','reference/after','reference/qa']:(OUT/d).mkdir(parents=True,exist_ok=True)
    original={p.relative_to(ROOT).as_posix():checksum(p) for f in ['R2_REPAIRED_008','R2_CAPTURE_PINS_011'] for p in (ROOT/f).rglob('*') if p.is_file()}
    xml=ROOT/'R2_FIX_REPORTS_009/native/verified_netlist.xml';x=ET.parse(xml).getroot()
    native={(n.get('ref'),n.get('pin')):net.get('name') for net in x.findall('./nets/net') for n in net.findall('node')}
    comps={c.get('ref'):{**{f.get('name'):f.text or '' for f in c.findall('./fields/field')},'Value':c.findtext('value')} for c in x.findall('./components/comp')}
    virtual={(r['Instance'],'1'):r['Net'] for r in csvrows(ROOT/'R2_CAPTURE_FINAL_008/checks/POWER_SYMBOLS.csv')}
    expected={**native,**virtual};pages=json.loads((ROOT/'R2_CAPTURE_FINAL_008/checks/VIEWER_PAGES.json').read_text())
    assert len(comps)==379 and len(native)==1035 and sum(c['Value']=='INA228AIDGSR' for c in comps.values())==12
    def patch(tree):
        cells=children(one(tree,'library'),'cell')
        for cell in cells:
            view=one(cell,'view');iface=one(view,'interface')
            if children(iface,'designator'):
                ref=one(iface,'designator')[1]
                if ref in SELECTION:
                    for p in children(iface,'property'):
                        if readable(p[1])=='Value':one(p,'string')[1]=Quoted(comps[ref]['Value'])
            for contents in children(view,'contents'):
                for page in children(contents,'page'):
                    if identifier(cell[1]) in [safe('P03_DIG'),safe('P05_VCI')]:
                        def refresh_label(node):
                            if not isinstance(node,list):return
                            if node and node[0]=='stringDisplay' and node[1]=='Values, feedback selection population and INA228 address straps preserved.':
                                node[1]=Quoted('R009: DUT feedback fitted; SRC link DNP. INA228 address straps unchanged.')
                            for child in node:refresh_label(child)
                        refresh_label(page)
                    for inst in children(page,'instance'):
                        if not children(inst,'designator'):continue
                        ref=one(inst,'designator')[1]
                        if ref not in SELECTION:continue
                        for p in children(inst,'property'):
                            key=readable(p[1]);vals={k:comps[ref][k] for k in ['Value','Population','Note']};vals['DNP']='yes' if comps[ref]['Population']=='DNP' else 'no'
                            if key in vals:one(p,'string')[1]=Quoted(vals[key])
        return tree
    def write(p,t):p.write_text(dump(t)+'\n',encoding='ascii',newline='\n')
    old=read((SRC/'R2_ALL_PINS_011.edf').read_text());new=patch(copy.deepcopy(old))
    target=OUT/'R2_ALL_DUT_012.edf';write(target,new);new=read(target.read_text())
    oldflat,oldprops,_=flatten(old,expected);flat,props,count=flatten(new,expected);assert flat==oldflat and count==13
    differences=[]
    for ref,cp in props.items():
        if ref not in comps:assert cp==oldprops[ref];continue
        for k in ['Value','Population','MPN','Manufacturer','Rating','Note']:
            if k in cp:assert cp[k]==quoted(comps[ref][k])[1:-1],(ref,k,cp[k],comps[ref][k])
        assert cp['DNP']==('yes' if comps[ref]['Population']=='DNP' else 'no')
        for key in cp:
            if cp[key]!=oldprops[ref].get(key):
                assert ref in SELECTION and key in ['Value','Population','DNP','Note']
                differences.append(dict(Reference=ref,Field=key,Before=oldprops[ref].get(key),After=cp[key]))
    assert {r['Reference'] for r in differences}==set(SELECTION)
    # Native pins + selected zero-ohm population prove the effective feedback path.
    paths=[]
    for rail,remote,local,targetnet in [('DIG','R505','R506','VDDI_DIG_DUT'),('VCI','R545','R546','VCI_DUT'),('VDDI','R525','R526','VDDI_SRC')]:
        def check(pops):
            fit=[r for r in [remote,local] if pops[r]=='FIT'];assert len(fit)==1
            nets={native[fit[0],p] for p in ['1','2']};assert targetnet in nets and any('FB_SEL' in n for n in nets)
            return fit[0],nets
        pops={r:comps[r]['Population'] for r in [remote,local]};fit,nets=check(pops)
        for bad in ['FIT','DNP']:
            try:check({remote:bad,local:bad})
            except AssertionError:pass
            else:raise AssertionError('invalid selection accepted')
        paths.append(dict(Rail=rail,Fitted=fit,FeedbackNet=targetnet,Nets=sorted(nets)))
    reports=[]
    for p in pages:
        name=p['name'];shutil.copyfile(SRC/'reference/after'/f'{name}.svg',OUT/'reference/before'/f'{name}.svg')
        if name!='ROOT':
            before=read((SRC/'edif'/f'{name}.edf').read_text());after=patch(copy.deepcopy(before));dest=OUT/'edif'/f'{name}.edf';write(dest,after);after=read(dest.read_text())
            keys=decode(before)[3];local={k:n for k,n in expected.items() if k in keys}
            assert flatten(after,local)[0]==flatten(before,local)[0]
            for idx in [3,4,5,6,7]:assert decode(before)[idx]==decode(after)[idx],(name,'geometry changed')
            assert_grid(after);sub=copy.deepcopy(new);one(one(sub,'design'),'cellRef')[1]=safe(name)
            assert decode(sub)[3:8]==decode(after)[3:8]
            result=page_model(sub,name,{k:n for k,n in native.items() if k in keys})[-1]
            reports.append(dict(Page=name,Geometry=result))
        Renderer(target,None if name=='ROOT' else safe(name)).render(OUT/'reference/after'/f'{name}.svg').save(OUT/'reference/qa'/f'{name}.png')
    assert_root_grid(new)
    assert all(checksum(ROOT/p)==h for p,h in original.items())
    cwrite(OUT/'checks/CHANGES.csv',differences);cwrite(OUT/'checks/PHYSICAL_PIN_NETS.csv',[r for r in flat if r['Reference'] in comps]);jwrite(OUT/'checks/NATIVE_PART_PROPERTIES.json',comps);jwrite(OUT/'checks/PAGE_VALIDATION.json',reports);jwrite(OUT/'checks/FEEDBACK_PATHS.json',paths);jwrite(OUT/'checks/SOURCE_SHA256.json',original)
    shutil.copyfile(xml,OUT/'checks/NATIVE_REFERENCE_NETLIST.xml')
    summary=dict(status='PASS_STATIC_CAPTURE_IMPORT_PENDING_HARDWARE_HOLD',parts=379,physical_pins=1035,channels=12,nc_pins=sum(n.startswith('unconnected-') for n in native.values()),pages=count,grid_mil=100,changed_parts=sorted(SELECTION),native_net_graph_unchanged=True,geometry_unchanged=True,negative_tests=['both links fitted rejected','neither link fitted rejected'],native_sha256=checksum(xml),edif_sha256=checksum(target),power_symbols=len(virtual),pwr_rtn_label_only=True)
    jwrite(OUT/'checks/VALIDATION.json',summary)
    viewer=(SRC/'COMPARE.html').read_text(encoding='utf-8').replace('011','__BEFORE__').replace('010','011').replace('__BEFORE__','012').replace('R2_ALL_PINS_012.edf','R2_ALL_DUT_012.edf')
    viewer=viewer.replace('23개 핀 묶음을 개별 핀 선·이름과 외부 공통 배선으로 수정했습니다. 100 mil 배치 크기는011과 같습니다.','DIG·VCI는 DUT 피드백, VDDI는 SRC 피드백입니다. 011의 좌표와 개별 핀을 유지했습니다.')
    (OUT/'COMPARE.html').write_text(viewer,encoding='utf-8')
    doc='''# Capture DUT 피드백 수정본 012

R2_ALL_DUT_012.edf 하나를 **새 Capture/Allegro Design Entry CIS 17.2 프로젝트**로 import하세요. 12개 기능 페이지 + ROOT가 함께 들어갑니다. 기존011에서 확인한 설정과 0.100 inch(100 mil) 그리드를 사용하고 추가 축소를 적용하지 마세요.

|전원|실장|미실장|피드백 기준|
|---|---|---|---|
|DIG|R505|R506|VDDI_DIG_DUT, 1.24 V 목표|
|VCI|R545|R546|VCI_DUT, 약 3.0 V 목표|
|VDDI|R526|R525|VDDI_SRC, 기존 유지|

각 쌍은 하나만 실장합니다. 둘 다 실장하면 션트가 우회되고, 둘 다 미실장하면 피드백이 끊깁니다. 변경은 무전원에서만 합니다.
기준 소스는 R2_REPAIRED_009의 새 KiCad 10.0.7 XML/ERC입니다. 기존011의 검증된 도면 배치를 사용해 실장 속성과 Value 표시를 갱신했습니다. 부품 핀/배선/라벨 좌표는 동일합니다. 그래픽 NC X 19개, 개별 핀 및 외부 공통 배선, 실제 접지 심볼과 PWR_RTN 라벨 전용 표현을 유지했습니다.

COMPARE.html에서011/012를 비교하세요. checks/CHANGES.csv는 네 점퍼의 변경, FEEDBACK_PATHS.json은 실장 선택을 반영한 경로 검증, PHYSICAL_PIN_NETS.csv는 새 KiCad 대비 핀 대조표입니다.
Capture import 후 P03의 R505/R506과 P05의 R545/R546 Value/DNP, P04의 R525/R526 유지 상태를 확인하세요. Capture DSN 넷리스트/DRC는 회사 PC에서 확인이 필요합니다. 이 미리보기는 EDIF 렌더링이며 Capture 화면이 아닙니다. NC X의 실제 Is No Connect 속성 인식도 미확인입니다.

DUT 분압 전류 약5.333 µA가 DIG/VCI 션트 측정에 포함됩니다. 실행 펌웨어의 자동 차감은 구현하지 않았습니다. 보드 DUT 넷이 기준이며 외부 케이블 이후 전압까지 보장하지 않습니다. DUT 피드백 루프 안정성은 미검증입니다. 기존008 데이터시트 보고서 중 DIG·VCI SRC 피드백 설명은 이번 수정으로 대체되며, 다른 미해결 항목과 제작 HOLD는 유지합니다.
'''
    for name in ['README_KO.md','README_KO.txt']:(OUT/name).write_text(doc,encoding='utf-8')
    with zipfile.ZipFile(ROOT/'R2_Capture17_DUT_012.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in OUT.rglob('*'):
            if p.is_file():z.write(p,OUT.name+'/'+p.relative_to(OUT).as_posix())
    print(json.dumps(summary))
if __name__=='__main__':main()
