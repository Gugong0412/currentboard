"""Uniform 2x schematic enlargement: 50 mil electrical grid -> 100 mil.
Distance units and electrical properties remain unchanged. Not a PCB scale change.
"""
import copy,csv,json,shutil,zipfile
from pathlib import Path
from build_capture_integrated import read,dump,flatten
from build_input_aux_grid_test import decode
import build_input_aux_grid_test as gridlib
from build_capture_final_008 import page_model
from export_capture_all import ROOT,children,one,safe,checksum,identifier
from render_capture_reference import Renderer
SRC=ROOT/'R2_CAPTURE_NC_009';OUT=ROOT/'R2_CAPTURE_GRID_010'
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def js(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def write(p,t):p.write_text(dump(t)+'\n',encoding='ascii',newline='\n')
def scale(t):
    if not isinstance(t,list):return
    if t and t[0]=='pt':t[1:]=[str(int(v)*2) for v in t[1:]];return
    if t and t[0] in ['textHeight','pathWidth','borderWidth']:t[1]=str(int(t[1])*2);return
    if t[:2]==['userData','GRIDRESOLUTION']:one(t,'integer')[1:]=['100','100'];return
    for x in t:scale(x)
def invert(t):
    if not isinstance(t,list):return
    if t and t[0]=='pt':
        assert all(int(v)%2==0 for v in t[1:]);t[1:]=[str(int(v)//2) for v in t[1:]];return
    if t and t[0] in ['textHeight','pathWidth','borderWidth']:t[1]=str(int(t[1])//2);return
    if t[:2]==['userData','GRIDRESOLUTION']:one(t,'integer')[1:]=['50','50'];return
    for x in t:invert(x)
def assert_grid(tree):
    d=decode(tree);g=gridlib.grid_stats(d)
    assert all(v['off_grid']==0 for v in g.values()),g
    for p in children(d[2],'portImplementation'):
        point=one(one(one(one(p,'connectLocation'),'figure'),'dot'),'pt')
        assert all(int(x)%100==0 for x in point[1:])
    return g
def assert_root_grid(tree):
    # Hierarchical blocks use instance IDs rather than physical designators.
    temp=copy.deepcopy(tree);lib=one(temp,'library')
    cells={identifier(c[1]):c for c in children(lib,'cell')}
    root=cells[one(one(temp,'design'),'cellRef')[1]]
    page=one(one(one(root,'view'),'contents'),'page')
    for i in children(page,'instance'):
        if not children(i,'designator'):i.append(['designator',identifier(i[1])])
        tr=one(i,'transform')
        if not children(tr,'orientation'):tr.append(['orientation','R0'])
        iface=one(one(cells[one(one(i,'viewRef'),'cellRef')[1]],'view'),'interface')
        for p in children(iface,'port'):
            if not children(p,'designator'):p.append(['designator',identifier(p[1])])
    return assert_grid(temp)
def main():
    gridlib.GRID=100
    for d in ['edif','checks','reference/before','reference/after','reference/qa']:(OUT/d).mkdir(parents=True,exist_ok=True)
    preserved={p.relative_to(ROOT).as_posix():checksum(p) for folder in ['R2_REPAIRED_008','R2_CAPTURE_FINAL_008','R2_CAPTURE_NC_009','R2_DATASHEET_REVIEW_008'] for p in (ROOT/folder).rglob('*') if p.is_file()}
    native={(r['Reference'],r['Pin']):r['ResolvedNet'] for r in rows(ROOT/'R2_CAPTURE_FINAL_008/checks/PHYSICAL_PIN_NETS.csv')}
    virtual={(r['Instance'],'1'):r['Net'] for r in rows(ROOT/'R2_CAPTURE_FINAL_008/checks/POWER_SYMBOLS.csv')}
    pages=json.loads((ROOT/'R2_CAPTURE_FINAL_008/checks/VIEWER_PAGES.json').read_text())
    reports=[];pinrows=[]
    for source in [SRC/'R2_ALL_NC_009.edf',*sorted((SRC/'edif').glob('*.edf'))]:
        old=read(source.read_text(encoding='ascii'));new=copy.deepcopy(old);scale(new)
        test=copy.deepcopy(new);invert(test);assert test==old,'Nonuniform alteration'
        target=OUT/('R2_ALL_GRID_010.edf' if source.parent==SRC else 'edif/'+source.name)
        write(target,new);parsed=read(target.read_text(encoding='ascii'));assert parsed==new
        expected={**native,**virtual}
        if source.parent!=SRC:expected={k:n for k,n in expected.items() if k in decode(old)[3]}
        assert flatten(parsed,expected)==flatten(old,expected)
        if source.parent!=SRC:
            name=source.stem;d=decode(parsed);g=assert_grid(parsed)
            _,_,_,geo=page_model(parsed,name,{k:n for k,n in native.items() if k in d[3]})
            bounds=one(one(d[2],'pageSize'),'rectangle');width=abs(int(bounds[2][1])-int(bounds[1][1]));height=abs(int(bounds[2][2])-int(bounds[1][2]))
            reports.append(dict(Page=name,Grid=g,Geometry=geo,WidthInch=width/1000,HeightInch=height/1000))
            oldpins=decode(old)[3]
            for k,p in d[3].items():
                assert p==(2*oldpins[k][0],2*oldpins[k][1])
                pinrows.append(dict(Page=name,Reference=k[0],Pin=k[1],OldX=oldpins[k][0],OldY=oldpins[k][1],NewX=p[0],NewY=p[1],Physical=k in native))
    target=OUT/'R2_ALL_GRID_010.edf';full=read(target.read_text(encoding='ascii'))
    rootgrid=assert_root_grid(full)
    for p in pages:
        name=p['name'];sub=copy.deepcopy(full)
        if name!='ROOT':
            one(one(sub,'design'),'cellRef')[1]=safe(name)
            d=decode(sub);assert_grid(sub);page_model(sub,name,{k:n for k,n in native.items() if k in d[3]})
        Renderer(target,None if name=='ROOT' else safe(name)).render(OUT/'reference/after'/f'{name}.svg').save(OUT/'reference/qa'/f'{name}.png')
        shutil.copyfile(SRC/'reference/after'/f'{name}.svg',OUT/'reference/before'/f'{name}.svg')
    with (OUT/'checks/PIN_COORDINATES.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(pinrows[0]));w.writeheader();w.writerows(pinrows)
    nc=rows(SRC/'checks/NC_CHANGES.csv')
    for r in nc:
        for k in ['X','Y','BodyX','BodyY','CrossHalfSizeMil']:r[k]=int(r[k])*2
    with (OUT/'checks/NC_CHANGES.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(nc[0]));w.writeheader();w.writerows(nc)
    assert len(nc)==19 and all(int(r['X'])%100==int(r['Y'])%100==0 for r in nc)
    viewer=(SRC/'COMPARE.html').read_text(encoding='utf-8').replace('009','010').replace('008','009').replace('R2_ALL_NC_010.edf','R2_ALL_GRID_010.edf').replace('50 mil','100 mil')
    viewer=viewer.replace('이 그림은 EDIF 자체 렌더링입니다.', '009를 가로·세로 2배 확대한 100 mil 도면입니다. 화면에 맞추면 모양은 같고 실제 치수만 달라집니다. 이 그림은 EDIF 자체 렌더링입니다.')
    (OUT/'COMPARE.html').write_text(viewer,encoding='utf-8',newline='\n')
    text='''# Capture 100 mil 전체 수정본 010

## 사용할 파일

**R2_ALL_GRID_010.edf** 하나를 새 Capture 프로젝트로 import하세요. 12개 기능 페이지와 ROOT가 함께 들어갑니다. 기존 008/009는 보존했습니다.

## 변경 방식

009의 부품·핀·배선·라벨·계층 포트·문자·NC X·접지 심볼·페이지 크기를 가로/세로 모두 2배 확대했습니다. 50 mil 접속 좌표가 100 mil(0.1 inch) 좌표가 됩니다. 좌표를 개별 반올림하지 않아 기존 간격과 배선 형태를 유지합니다. Fit to Page에서는 이전과 비슷하게 보입니다. 최대 페이지 폭은46.9 inch이며 페이지 치수는 checks/PAGE_VALIDATION.json에 있습니다. 이는 회로도 표시 크기이고 실물 PCB 풋프린트 크기를 바꾸는 작업이 아닙니다.

## Import 및 편집 설정

1. 기존 cache와 섞이지 않도록 새 프로젝트로 import합니다.
2. Import 최소 pin-to-pin spacing을 선택할 수 있으면 **0.100 inch**로 설정합니다. 추가 0.5배 축소 또는 50 mil 변환은 하지 않습니다.
3. 페이지가 잘리면 Schematic Page Properties → Page Size에서 생성된 크기를 수용하는 Custom 크기를 사용합니다. Grid Reference의 Width는 변경할 필요가 없습니다.
4. 편집 그리드는 기준 pin-to-pin 0.100 inch, Options → Preferences → Grid Display의 Schematic Page Editor를 **1/1**, Pointer snap to grid를 켜서 사용합니다. 기존 프로젝트의 기준값이0.050 inch라면 1/1만 바꾸는 것으로100mil이 되지 않으므로 새 import의 기준 간격부터 확인합니다.
5. INPUT_AUX, MCU, VGL 등에서 핀에 배선을 붙여 확인한 후 undo하고, 전체 DSN DRC와 export netlist를 확인합니다.

## 검증·유지 사항

전체/개별 EDIF를 다시 읽어 기존379개 부품 속성·1,035핀 연결·12채널과 비교했습니다. 214개 가상 접지 심볼은 실물 BOM과 구분합니다. 부품 핀 절대좌표/심볼 내부 핀 좌표/instance origin/배선 vertex/넷 라벨 접속점/계층 포트가100mil 격자 위에 있는지 검사했습니다. 전체 변환을 역으로1/2 축소하면 원본 EDIF 구문과 정확히 일치하는지도 검사했습니다.

009의 NC 19개 핀 선과 X, PWR_RTN 배선+라벨 전용, GND/GND_F/USB_GND 분리는 유지됩니다. 부품 Value·MPN·DNP와 펌웨어는 변경하지 않았습니다. 008 데이터시트 보고서의 전기적 미해결 항목도 그대로입니다.

**확인 한계:** 실제 Capture17.2 import/DSN/DRC는 미실행입니다. NC X는 그래픽이며 실제 Is No Connect 속성은 보증하지 않습니다. 임의 배율 변환을 적용한 importer 결과까지 정렬을 보증하지 않습니다.

COMPARE.html은009/010비교, checks/PIN_COORDINATES.csv는전후 핀 좌표입니다.
'''
    for name in ['README_KO.md','README_KO.txt']:(OUT/name).write_text(text,encoding='utf-8',newline='\n')
    assert all(checksum(ROOT/p)==h for p,h in preserved.items())
    summary=dict(status='PASS_STATIC_100MIL_CAPTURE_IMPORT_PENDING',grid_mil=100,uniform_scale=2,total_pages=13,physical_parts=379,physical_pins=1035,power_symbols=214,nc_pins=19,channels=12,connectivity_and_properties_unchanged=True,inverse_transform_identical=True,capture_drc=False,source_files_unchanged=len(preserved),edif_sha256=checksum(target))
    js(OUT/'checks/VALIDATION.json',summary);js(OUT/'checks/PAGE_VALIDATION.json',reports);js(OUT/'checks/ROOT_GRID.json',rootgrid);js(OUT/'checks/SOURCE_SHA256.json',preserved)
    package();print(json.dumps(summary))
def package():
    with zipfile.ZipFile(ROOT/'R2_Capture17_100mil_010.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob('*')):
            if p.is_file():z.write(p,OUT.name+'/'+p.relative_to(OUT).as_posix())
if __name__=='__main__':main()
