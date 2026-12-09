"""Restore visible NC pin shafts and regular crosses; preserve electrical data."""
import copy,csv,json,shutil,zipfile
from pathlib import Path
from build_capture_integrated import read,dump,flatten
from build_input_aux_grid_test import decode,xy
from build_capture_final_008 import page_model
from export_capture_all import ROOT,children,one,identifier,safe,path,checksum
from render_capture_reference import Renderer
SRC=ROOT/'R2_CAPTURE_FINAL_008';OUT=ROOT/'R2_CAPTURE_NC_009'
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
native={(r['Reference'],r['Pin']):r['ResolvedNet'] for r in rows(SRC/'checks/PHYSICAL_PIN_NETS.csv')}
virtual={(r['Instance'],'1'):r['Net'] for r in rows(SRC/'checks/POWER_SYMBOLS.csv')}
nc={k:n for k,n in native.items() if n.startswith('unconnected-')}
pages=json.loads((SRC/'checks/VIEWER_PAGES.json').read_text())
def write(p,x):p.write_text(dump(x)+'\n',encoding='ascii',newline='\n')
def patch_page(tree,name):
    d=decode(tree);lib,cells,page,pins,local,origins,routes,labels,heights=d
    targets={k:p for k,p in pins.items() if k in nc};removed=0
    for g in list(children(page,'commentGraphics')):
        figures=children(g,'figure');pairs=[]
        for f in figures:
            ps=children(f,'path')
            if len(ps)==1:
                pts=[xy(p) for p in one(ps[0],'pointList')[1:]]
                if len(pts)==2:pairs.append(pts)
        if len(pairs)!=2:continue
        flat=[p for line in pairs for p in line];cx=sum(p[0] for p in flat)/4;cy=sum(p[1] for p in flat)/4
        if not all(a[0]!=b[0] and a[1]!=b[1] for a,b in pairs):continue
        if max(p[0] for p in flat)-min(p[0] for p in flat)>250:continue
        if any(abs(cx-x)<=60 and abs(cy-y)<=60 for x,y in targets.values()):page.remove(g);removed+=1
    assert removed==len(targets),(name,'old NC marks',removed,len(targets))
    result=[]
    for (ref,num),(x,y) in targets.items():
        inst=next(i for i in children(page,'instance') if one(i,'designator')[1]==ref)
        assert one(one(inst,'transform'),'orientation')[1]=='R0'
        cell=cells[one(one(inst,'viewRef'),'cellRef')[1]];iface=one(one(cell,'view'),'interface');symbol=one(iface,'symbol')
        port=next(p for p in children(iface,'port') if one(p,'designator')[1]==num)
        imp=next(p for p in children(symbol,'portImplementation') if p[1]==identifier(port[1]))
        rects=[r for f in children(symbol,'figure') for r in children(f,'rectangle')]
        assert len(rects)==1,(ref,'body rectangle')
        a,b=map(xy,rects[0][1:]);xmin,xmax=sorted((a[0],b[0]));ymin,ymax=sorted((a[1],b[1]));px,py=local[ref,num]
        if px<xmin:body=(xmin,py)
        elif px>xmax:body=(xmax,py)
        elif py<ymin:body=(px,ymin)
        elif py>ymax:body=(px,ymax)
        else:raise AssertionError((ref,num,'pin is inside body'))
        # A true symbol pin shaft, not a single-pin electrical net or a PCB part.
        imp.append(read(path([body,(px,py)],'GRAPHIC')))
        cross=read('(commentGraphics '+path([(x-50,y-50),(x+50,y+50)])+' '+path([(x-50,y+50),(x+50,y-50)])+')')
        page.append(cross)
        assert x%50==y%50==0
        result.append(dict(Page=name,Reference=ref,Pin=num,Net=nc[ref,num],X=x,Y=y,BodyX=body[0]+origins[ref][0],BodyY=body[1]+origins[ref][1],CrossHalfSizeMil=50,NativeCaptureNC='UNVERIFIED_GRAPHICS_ONLY'))
    # No net, pin endpoint, component property or reference is changed.
    page_model(tree,name,{k:n for k,n in native.items() if k in pins})
    return result
def main():
    for d in ['edif','checks','reference/before','reference/after','reference/qa']:(OUT/d).mkdir(parents=True,exist_ok=True)
    before={p.relative_to(ROOT).as_posix():checksum(p) for folder in ['R2_REPAIRED_008','R2_CAPTURE_FINAL_008','R2_DATASHEET_REVIEW_008'] for p in (ROOT/folder).rglob('*') if p.is_file()}
    edits=[]
    for p in pages:
        name=p['name']
        shutil.copyfile(SRC/'reference/after'/f'{name}.svg',OUT/'reference/before'/f'{name}.svg')
        if name=='ROOT':continue
        old=read((SRC/'edif'/f'{name}.edf').read_text(encoding='ascii'));tree=copy.deepcopy(old)
        physical={k:n for k,n in native.items() if k in decode(old)[3]};vir={k:n for k,n in virtual.items() if k in decode(old)[3]}
        edits+=patch_page(tree,name)
        target=OUT/'edif'/f'{name}.edf';write(target,tree)
        assert flatten(read(target.read_text()),{**physical,**vir})==flatten(old,{**physical,**vir})
    old=read((SRC/'R2_ALL_FINAL_008.edf').read_text(encoding='ascii'));tree=copy.deepcopy(old);design=one(one(tree,'design'),'cellRef');rootcell=design[1]
    full_edits=[]
    for p in pages:
        if p['name']=='ROOT':continue
        design[1]=safe(p['name']);full_edits+=patch_page(tree,p['name'])
    design[1]=rootcell
    assert full_edits==edits and len(edits)==19
    target=OUT/'R2_ALL_NC_009.edf';write(target,tree)
    assert flatten(read(target.read_text()),{**native,**virtual})==flatten(old,{**native,**virtual})
    for p in pages:
        Renderer(target,None if p['name']=='ROOT' else safe(p['name'])).render(OUT/'reference/after'/f'{p["name"]}.svg').save(OUT/'reference/qa'/f'{p["name"]}.png')
    with (OUT/'checks/NC_CHANGES.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(edits[0]));w.writeheader();w.writerows(edits)
    viewer=(SRC/'COMPARE.html').read_text(encoding='utf-8').replace('008','009').replace('005','008').replace('R2_ALL_FINAL_009.edf','R2_ALL_NC_009.edf')
    viewer=viewer.replace('50 mil 그리드 ·','NC 19핀 선 복원 · X 크기 통일 · 50 mil 그리드 ·')
    (OUT/'COMPARE.html').write_text(viewer,encoding='utf-8',newline='\n')
    text='''# Capture NC 표시 수정본 009

전체 파일은 **R2_ALL_NC_009.edf**입니다. 새 프로젝트로 한 번만 import하세요. 기존 008과 보고서는 보존했습니다.

008에서 NC 19개 핀의 접속 좌표는 있었지만 부품 몸체에서 핀 끝까지 선이 없었고, X 그래픽은 좌표 변환으로 크기가 달라졌습니다. 009는 portImplementation에 핀 선을 추가하고 핀 끝의 X를 반폭 50 mil로 통일했습니다. 연결된 넷 wire를 새로 만드는 방식이 아니며 미연결 상태를 유지합니다.

대상: J100.3, U100.4/7/10/13, U810.2/6/7, U830.2/4/8/10/13/15, J1100.6/7/8, J1200.A8/B8.

379개 부품 속성, 1,035핀 연결, 19개 NC, 12채널, 기존 그리드와 접지 도메인을 비교했습니다. PWR_RTN 라벨 전용 구성은 그대로입니다. 008 데이터시트 검토의 전기적 판단은 유지되며 새로운 전기적 설계 수정은 없습니다.

**한계:** X는 EDIF 그래픽입니다. Capture의 실제 Is No Connect 속성/DRC 면제는 확인하지 않았습니다. 실제 importer의 핀 선 처리와 X 모양도 회사 PC에서 확인해야 합니다. NC 핀에 별도 wire를 추가하지 마세요. 필요한 경우 Capture의 Place → No Connect 또는 핀 속성에서 Is No Connect를 설정하고 DRC로 확인하세요.

COMPARE.html에서 008/009를 비교할 수 있습니다. checks/NC_CHANGES.csv는 각 NC 핀 위치표입니다. 실제 Capture 로딩 화면이 아니라 EDIF 렌더링 미리보기입니다.
'''
    for n in ['README_KO.md','README_KO.txt']:(OUT/n).write_text(text,encoding='utf-8',newline='\n')
    assert all(checksum(ROOT/p)==h for p,h in before.items())
    summary=dict(status='PASS_STATIC_NC_VISUAL_FIX_CAPTURE_IMPORT_PENDING',nc_pins=19,physical_pins=1035,parts=379,channels=12,connectivity_and_properties_unchanged=True,pin_locations_unchanged=True,native_capture_no_connect_property=False,source_files_unchanged=len(before),edif_sha256=checksum(target))
    (OUT/'checks/VALIDATION.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    (OUT/'checks/SOURCE_SHA256.json').write_text(json.dumps(before,indent=2)+'\n',encoding='utf-8')
    package();print(json.dumps(summary))
def package():
    with zipfile.ZipFile(ROOT/'R2_Capture17_NC_009.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob('*')):
            if p.is_file():z.write(p,OUT.name+'/'+p.relative_to(OUT).as_posix())
if __name__=='__main__':main()
