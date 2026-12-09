"""Rebind Capture013 layout to native011 VCI SRC revision."""
import copy,csv,json,shutil,zipfile,xml.etree.ElementTree as ET
from build_capture_integrated import read,dump,flatten,props_edif,Quoted
from export_capture_all import ROOT,children,one,identifier,readable,safe,checksum,quoted,property_
from build_input_aux_grid_test import decode
import build_input_aux_grid_test as gridlib
from build_capture_final_008 import page_model
from build_capture_grid_010 import assert_grid,assert_root_grid
from render_capture_reference import Renderer
from build_vci_src_011 import CHANGES
SELECTION=CHANGES
SRC=ROOT/'R2_CAPTURE_SRC5_013';OUT=ROOT/'R2_CAPTURE_SRC_014'
def csvrows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def jwrite(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def cwrite(p,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    gridlib.GRID=100
    for d in ['edif','checks','reference/before','reference/after','reference/qa']:(OUT/d).mkdir(parents=True,exist_ok=True)
    original={p.relative_to(ROOT).as_posix():checksum(p) for f in ['R2_REPAIRED_010','R2_CAPTURE_SRC5_013'] for p in (ROOT/f).rglob('*') if p.is_file()}
    xml=ROOT/'R2_FIX_REPORTS_011/native/verified_netlist.xml';x=ET.parse(xml).getroot()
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
                    if identifier(cell[1]) in [safe('P05_VCI')]:
                        def refresh_label(node):
                            if not isinstance(node,list):return
                            if node and node[0]=='stringDisplay' and node[1]=='R009: DUT feedback fitted; SRC link DNP. INA228 address straps unchanged.':
                                node[1]=Quoted('R011: VCI SRC feedback fitted; DUT link DNP. Shunt remains 100 ohm.')
                            for child in node:refresh_label(child)
                        refresh_label(page)
                    for inst in children(page,'instance'):
                        if not children(inst,'designator'):continue
                        ref=one(inst,'designator')[1]
                        if ref not in SELECTION:continue
                        for k in ['Value','Population','MPN','Manufacturer','Rating','Note']:
                            if k not in props_edif(inst):inst.append(read(property_(k,comps[ref][k])))
                        for p in children(inst,'property'):
                            key=readable(p[1]);vals={k:comps[ref][k] for k in ['Value','Population','MPN','Manufacturer','Rating','Note']};vals['DNP']='yes' if comps[ref]['Population']=='DNP' else 'no'
                            if key in vals:one(p,'string')[1]=Quoted(quoted(vals[key])[1:-1])
        return tree
    def write(p,t):p.write_text(dump(t)+'\n',encoding='ascii',newline='\n')
    old=read((SRC/'R2_ALL_SRC5_013.edf').read_text());new=patch(copy.deepcopy(old))
    target=OUT/'R2_ALL_SRC_014.edf';write(target,new);new=read(target.read_text())
    oldflat,oldprops,_=flatten(old,expected);flat,props,count=flatten(new,expected);assert flat==oldflat and count==13
    differences=[]
    for ref,cp in props.items():
        if ref not in comps:assert cp==oldprops[ref];continue
        for k in ['Value','Population','MPN','Manufacturer','Rating','Note']:
            if k in cp:assert cp[k]==quoted(comps[ref][k])[1:-1],(ref,k,cp[k],comps[ref][k])
        assert cp['DNP']==('yes' if comps[ref]['Population']=='DNP' else 'no')
        for key in cp:
            if cp[key]!=oldprops[ref].get(key):
                assert ref in SELECTION and key in ['Value','Population','DNP','Note','MPN','Manufacturer','Rating']
                differences.append(dict(Reference=ref,Field=key,Before=oldprops[ref].get(key),After=cp[key]))
    assert {r['Reference'] for r in differences}==set(SELECTION)
    # Native pins + selected zero-ohm population prove the effective feedback path.
    paths=[]
    for rail,remote,local,targetnet in [('DIG','R505','R506','VDDI_DIG_SRC'),('VCI','R545','R546','VCI_SRC'),('VDDI','R525','R526','VDDI_SRC')]:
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
    viewer=(SRC/'COMPARE.html').read_text(encoding='utf-8').replace('013','__OLD__').replace('012','013').replace('__OLD__','014').replace('R2_ALL_SRC5_014.edf','R2_ALL_SRC_014.edf')
    viewer=viewer.replace('VCI는 DUT','VCI는 SRC').replace('VCI는DUT','VCI는SRC').replace('VCI는 DUT,','VCI는 SRC,').replace('VCI DUT','VCI SRC').replace('DIG는 5Ω·SRC 피드백, VCI는 DUT, VDDI는 SRC 유지.','DIG 5Ω·SRC, VCI SRC, VDDI SRC.')
    (OUT/'COMPARE.html').write_text(viewer,encoding='utf-8')
    doc="""# Capture014 — VCI SRC 피드백

R2_ALL_SRC_014.edf 하나를 새 Capture/Allegro Design Entry CIS17.2 프로젝트로 import합니다.
100mil(0.100inch) 배치, 기능별12페이지+ROOT1장. 이전013은 보존했습니다.

- VCI: R545 DNP / R546 FIT. SRC3.0V 설정, R547=100Ω 유지.
- DIG: R505 DNP / R506 FIT. R507=5Ω, SRC1.24V 유지. 정확한 구매 MPN 미확정.
- VDDI: R525 DNP / R526 FIT. SRC 피드백 유지.

KiCad R2_REPAIRED_011의 새 넷리스트와 대조했습니다. 379부품/1035핀/12채널/19NC/214접지심볼 유지.
100mil, 개별핀·외부 공통배선, PWR_RTN 라벨전용, 값 표시를 유지했습니다.
P05_VCI에서 R545=0R[DNP], R546=0R을 확인하세요. COMPARE.html로013/014 비교가 가능합니다.
checks/CHANGES.csv, FEEDBACK_PATHS.json 참조. MCU 문서는 ../R2_REPAIRED_011/MCU_PIN_GUIDE_KO.md입니다.
DIG와 VCI 모두 분압전류가 션트를 우회하므로 DUT 분압전류를 차감하지 않습니다. 실행 펌웨어 검증은 별도입니다.
실제 Capture17.2 import/DSN netlist/NC 속성/DRC 및 하드웨어 응답은 미검증. 기존 제작 HOLD 유지.
"""
    for name in ['README_KO.md','README_KO.txt']:(OUT/name).write_text(doc,encoding='utf-8')
    with zipfile.ZipFile(ROOT/'R2_Capture17_SRC_014.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in OUT.rglob('*'):
            if p.is_file():z.write(p,OUT.name+'/'+p.relative_to(OUT).as_posix())
    print(json.dumps(summary))
if __name__=='__main__':main()
