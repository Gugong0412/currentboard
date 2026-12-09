"""Individual pin labels/shafts and external common wires for grouped pins."""
import copy,csv,json,re,shutil,zipfile
from build_capture_integrated import read,dump,flatten,props_edif
from build_input_aux_grid_test import decode,xy,pos
import build_input_aux_grid_test as gridlib
from build_capture_final_008 import page_model
from build_capture_grid_010 import assert_grid,assert_root_grid
from export_capture_all import ROOT,children,one,safe,identifier,path,checksum
from render_capture_reference import Renderer
SRC=ROOT/'R2_CAPTURE_GRID_010';OUT=ROOT/'R2_CAPTURE_PINS_011'
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
native={(r['Reference'],r['Pin']):r['ResolvedNet'] for r in rows(ROOT/'R2_CAPTURE_FINAL_008/checks/PHYSICAL_PIN_NETS.csv')}
virtual={(r['Instance'],'1'):r['Net'] for r in rows(ROOT/'R2_CAPTURE_FINAL_008/checks/POWER_SYMBOLS.csv')}
pages=json.loads((ROOT/'R2_CAPTURE_FINAL_008/checks/VIEWER_PAGES.json').read_text())
def write(p,t):p.write_text(dump(t)+'\n',encoding='ascii',newline='\n')
def patch(tree,name):
    d=decode(tree);lib,cells,page,pins,local,origins,routes,labels,heights=d
    tech=one(lib,'technology')
    if not any(f[1]=='INDIVIDUAL_PIN' for f in children(tech,'figureGroup')):tech.append(read('(figureGroup INDIVIDUAL_PIN (pathWidth 0) (textHeight 136))'))
    groups=[];changes=[]
    for inst in children(page,'instance'):
        ref=one(inst,'designator')[1];cell=cells[one(one(inst,'viewRef'),'cellRef')[1]]
        iface=one(one(cell,'view'),'interface');symbol=one(iface,'symbol')
        for anno in list(children(symbol,'annotate')):
            text=one(anno,'stringDisplay')[1];match=re.match(r'^(\S+,\S+)\s+',text)
            if not match:continue
            nums=match[1].split(',');netnames={native[ref,n] for n in nums};assert len(netnames)==1
            netname=netnames.pop();net=next(n for n in children(page,'net') if props_edif(n)['SourceNativeNet']==netname)
            rects=[r for f in children(symbol,'figure') for r in children(f,'rectangle')];assert len(rects)==1
            a,b=map(xy,rects[0][1:]);xmin,xmax=sorted((a[0],b[0]));ox,oy=origins[ref]
            pps=[local[ref,n] for n in nums];assert len({p[0] for p in pps})==1
            px=pps[0][0];left=px<xmin;assert left or px>xmax
            bx=xmin if left else xmax;nx=px+(100 if left else -100)
            assert abs(nx-bx)>=200 and nx%100==0
            # Delete the former single center-to-body wire. Real connections
            # remain outside the symbol and are kept as the common bus.
            ylo=min(y for x,y in pps)+oy;yhi=max(y for x,y in pps)+oy
            lo,hi=sorted((px+ox,bx+ox));removed=0
            for fig in list(children(net,'figure')):
                for pat in list(children(fig,'path')):
                    pts=[xy(p) for p in one(pat,'pointList')[1:]];segments=list(zip(pts,pts[1:]));keep=[]
                    for a,b in segments:
                        if a[1]==b[1] and ylo<=a[1]<=yhi and min(a[0],b[0])>=lo and max(a[0],b[0])<=hi:
                            removed+=1
                        else:keep.append((a,b))
                    if len(keep)!=len(segments):
                        fig.remove(pat)
                        for a,b in keep:fig.append(read(path([a,b],'WIRE'))[2])
                if len(fig)==2:net.remove(fig)
            assert removed>=1,(ref,nums,'missing old body wire')
            symbol.remove(anno)
            newys={};previous=None
            for num in sorted(nums,key=lambda n:-local[ref,n][1]):
                yy=local[ref,num][1]
                newys[num]=yy if previous is None else min(yy,previous-200)
                previous=newys[num]
            for num in nums:
                port=next(p for p in children(iface,'port') if one(p,'designator')[1]==num)
                imp=next(p for p in children(symbol,'portImplementation') if p[1]==identifier(port[1]))
                _,oldpy=local[ref,num];py=newys[num];pos(imp)[1:]=[str(nx),str(py)]
                imp.append(read(path([(bx,py),(nx,py)],'GRAPHIC')))
                pinname=props_edif(port)['PinName'];label=f'{num} {pinname}'
                just='CENTERLEFT' if left else 'CENTERRIGHT';tx=bx+(100 if left else -100)
                symbol.append(read(f'(annotate (stringDisplay "{label}" (display INDIVIDUAL_PIN (justify {just}) (origin (pt {tx} {py})))))'))
                oldpoint=(px+ox,oldpy+oy);newpoint=(nx+ox,py+oy);buspoint=(px+ox,py+oy)
                branch=[newpoint,buspoint]
                if buspoint!=oldpoint:branch.append(oldpoint)
                net.append(read(path(branch,'WIRE')))
                net.append(read(f'(figure WIRE (dot (pt {buspoint[0]} {buspoint[1]})))'))
                changes.append(dict(Page=name,Reference=ref,Pin=num,PinName=pinname,Net=netname,OldX=oldpoint[0],OldY=oldpoint[1],NewX=newpoint[0],NewY=newpoint[1],ExternalBusX=oldpoint[0]))
            groups.append(dict(Page=name,Reference=ref,OldLabel=text,Pins=','.join(nums),Net=netname,RemovedCenterWireSegments=removed))
    after=decode(tree)
    changed={(r['Reference'],r['Pin']) for r in changes}
    for k,p in pins.items():
        if k not in changed:assert after[3][k]==p
    page_model(tree,name,{k:n for k,n in native.items() if k in pins});assert_grid(tree)
    return groups,changes
def main():
    gridlib.GRID=100
    for d in ['edif','checks','reference/before','reference/after','reference/qa']:(OUT/d).mkdir(parents=True,exist_ok=True)
    hashes={p.relative_to(ROOT).as_posix():checksum(p) for f in ['R2_REPAIRED_008','R2_CAPTURE_GRID_010','R2_CAPTURE_NC_009','R2_DATASHEET_REVIEW_008'] for p in (ROOT/f).rglob('*') if p.is_file()}
    groups=[];changes=[]
    for p in pages:
        name=p['name'];shutil.copyfile(SRC/'reference/after'/f'{name}.svg',OUT/'reference/before'/f'{name}.svg')
        if name=='ROOT':continue
        old=read((SRC/'edif'/f'{name}.edf').read_text());new=copy.deepcopy(old);g,c=patch(new,name);groups+=g;changes+=c
        dest=OUT/'edif'/f'{name}.edf';write(dest,new);expected={k:n for k,n in {**native,**virtual}.items() if k in decode(old)[3]}
        assert flatten(read(dest.read_text()),expected)==flatten(old,expected)
    old=read((SRC/'R2_ALL_GRID_010.edf').read_text());new=copy.deepcopy(old);design=one(one(new,'design'),'cellRef');root=design[1];gg=[];cc=[]
    for p in pages:
        if p['name']=='ROOT':continue
        design[1]=safe(p['name']);g,c=patch(new,p['name']);gg+=g;cc+=c
    design[1]=root;assert gg==groups and cc==changes
    assert len(groups)==23 and len(changes)==58
    target=OUT/'R2_ALL_PINS_011.edf';write(target,new);parsed=read(target.read_text())
    assert flatten(parsed,{**native,**virtual})==flatten(old,{**native,**virtual})
    assert_root_grid(parsed)
    for p in pages:
        Renderer(target,None if p['name']=='ROOT' else safe(p['name'])).render(OUT/'reference/after'/f'{p["name"]}.svg').save(OUT/'reference/qa'/f'{p["name"]}.png')
    for filename,data in [('GROUPS.csv',groups),('PIN_CHANGES.csv',changes)]:
        with (OUT/'checks'/filename).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    viewer=(SRC/'COMPARE.html').read_text(encoding='utf-8').replace('010','011').replace('009','010').replace('R2_ALL_GRID_011.edf','R2_ALL_PINS_011.edf')
    viewer=viewer.replace('010를 가로·세로 2배 확대한 100 mil 도면입니다. 화면에 맞추면 모양은 같고 실제 치수만 달라집니다.', '23개 핀 묶음을 개별 핀 선·이름과 외부 공통 배선으로 수정했습니다. 100 mil 배치 크기는010과 같습니다.')
    (OUT/'COMPARE.html').write_text(viewer,encoding='utf-8',newline='\n')
    doc='''# Capture 개별 핀 표시 수정본 011

**R2_ALL_PINS_011.edf** 하나를 새 프로젝트로 import합니다. 100 mil(0.100 inch) 기준과010의 도면 크기는 유지합니다. 추가 축소를 적용하지 마세요.

## 수정 내용

U200의 `10,11,12 AVIN` 등 합쳐진 핀 문구를 없애고 각 핀을 따로 표시했습니다. 예: `10 AVIN`, `11 PVIN`, `12 PVIN`. 부품 몸체에서 각 핀으로 선이 나오고, 핀 바깥의 짧은 배선들이 공통 배선에 연결됩니다. 접속점에 점을 표시했습니다. 실제 핀 이름을 사용하여 PGND와 EP_GND 등도 구분했습니다.

동일한 표현이 있던 U200/U300/U400/U600/U620/U830/J1200/U1200의23개 묶음,58개 핀에 적용했습니다. 상세목록은 checks/GROUPS.csv와 PIN_CHANGES.csv입니다. 기존 핀은 서로 다른 좌표였으나 라벨과 선이 합쳐져 있었던 문제입니다. 공통 배선의 X 위치를 유지하고 해당 핀 접속점을 몸체 쪽으로100mil 이동해 외부 배선을 확보했습니다. 묶음 안의 세로 핀 간격은 최소200mil로 확보하여 개별 이름을 읽을 수 있게 했습니다.

## 검증

379개 부품 속성과1,035핀 넷 연결을010과 대조했습니다. 12채널·19개NC·PWR_RTN 라벨 전용·접지 분리 유지. 수정 대상 외의 핀 좌표는 그대로이며, 핀/배선/라벨 접속점/계층 포트100mil 검사와 실제 배선 도형의 접속 검사를 통과했습니다. KiCad 원본과008~010은 수정하지 않았습니다. 데이터시트 보고서의 미해결 설계 항목은 그대로입니다.

COMPARE.html은010/011비교입니다. 실제 Capture17.2 import/DSN/DRC는 미실행이므로 회사 PC에서 U200/U300의 각 핀 선택·배선 접속 및 전체 넷리스트를 확인해 주세요. NC X의 실제 Is No Connect 속성 인식은 여전히 미확인입니다.
'''
    for name in ['README_KO.md','README_KO.txt']:(OUT/name).write_text(doc,encoding='utf-8',newline='\n')
    assert all(checksum(ROOT/p)==h for p,h in hashes.items())
    summary=dict(status='PASS_STATIC_INDIVIDUAL_PINS_CAPTURE_IMPORT_PENDING',groups=len(groups),changed_pins=len(changes),parts=379,physical_pins=1035,channels=12,nc_pins=19,grid_mil=100,connectivity_and_properties_unchanged=True,unaffected_pin_coordinates_unchanged=True,source_files_unchanged=len(hashes),edif_sha256=checksum(target))
    (OUT/'checks/VALIDATION.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    (OUT/'checks/SOURCE_SHA256.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8')
    package();print(json.dumps(summary))
def package():
    with zipfile.ZipFile(ROOT/'R2_Capture17_IndividualPins_011.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob('*')):
            if p.is_file():z.write(p,OUT.name+'/'+p.relative_to(OUT).as_posix())
if __name__=='__main__':main()
