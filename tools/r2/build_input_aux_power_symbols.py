"""INPUT_AUX trial: explicit EDIF global-symbol cells instead of ground bars.

Uses documented ORCADVIEWTYPE=GLOBAL_SYMBOL and Schematic_TSC implicitPortClass.
Capture 17.2 runtime recognition is a required target-side acceptance check.
"""
import collections, copy, csv, json, shutil, zipfile
from pathlib import Path
from build_input_aux_grid_test import decode, grid_stats, csvwrite, xy
from build_capture_integrated import read, dump, flatten, props_edif
from build_capture_consolidated import geometry
from export_capture_all import ROOT, children, one, identifier, checksum, property_, path, disp
from capture_value_display import validate_value_displays
from render_capture_reference import Renderer

OLD=ROOT/'R2_CAPTURE_INPUT_AUX_GRID_006'
OUT=ROOT/'R2_CAPTURE_INPUT_AUX_POWER_007'
SOURCE=OLD/'INPUT_AUX_GRID_006.edf'
MANUAL='https://www.scribd.com/document/97429610/DXL1702'

def power_cell(net):
    # One electrical pin at the symbol origin; remaining strokes are local
    # symbol graphics and never page-level wires. Two separate names/domains.
    stem=path([(0,0),(0,-100)])
    bars=' '.join(path([(-w,y),(w,y)]) for w,y in [(100,-100),(65,-150),(25,-200)])
    return read(f'''(cell R2_POWER_{net} (cellType GENERIC)
      (property ORCADVIEWTYPE (string "GLOBAL_SYMBOL"))
      (view NORMAL (viewType SCHEMATIC)
       (interface
        (property (rename X_Value "Value") (string "{net}"))
        (port P (direction INOUT) (designator "1")
         (property PinName (string "{net}"))
         (property IMPLICITPORTCLASS (string "{net}") (owner "Schematic_TSC")))
        (symbol
         (portImplementation P (connectLocation (figure GRAPHIC (dot (pt 0 0)))))
         {stem} {bars}
         (propertyDisplay X_Value {disp((170,-100),'POWER_TEXT','CENTERLEFT')})
        ))))''')

def global_audit(tree,physical_refs):
    lib,cells,page,pins,local,origins,routes,labels,heights=decode(tree)
    virtual={};expected_class={};anchor_labels=copy.deepcopy(labels)
    for inst in children(page,'instance'):
        ref=one(inst,'designator')[1]
        if ref in physical_refs:continue
        cell=cells[one(one(inst,'viewRef'),'cellRef')[1]]
        assert props_edif(cell)['ORCADVIEWTYPE']=='GLOBAL_SYMBOL'
        iface=one(one(cell,'view'),'interface');ports=children(iface,'port');assert len(ports)==1
        net=props_edif(ports[0])['IMPLICITPORTCLASS'];assert net in ('GND','PWR_RTN')
        assert props_edif(inst)['Value']==net
        expected_class[ref]=net
        assert pins[ref,'1']==origins[ref] and all(v%50==0 for v in origins[ref])
        x,y=origins[ref];anchor_labels[net].append((x,y,'CENTERLEFT'))
    for net in children(page,'net'):
        nn=props_edif(net)['SourceNativeNet']
        for pr in one(net,'joined')[1:]:
            iid=one(pr,'instanceRef')[1]
            inst=next(i for i in children(page,'instance') if identifier(i[1])==iid)
            ref=one(inst,'designator')[1]
            if ref not in physical_refs:
                assert pr[1]=='P' and expected_class[ref]==nn,('global name conflicts with explicit net',ref,nn)
                assert (ref,'1') not in virtual
                virtual[ref,'1']=nn
    assert len(virtual)==len(expected_class)==23
    return virtual,anchor_labels

def main():
    OUT.mkdir(exist_ok=True);original_hash=checksum(SOURCE)
    original=read(SOURCE.read_text(encoding='ascii'));tree=copy.deepcopy(original)
    d=decode(tree);lib,cells,page,pins,local,origins,routes,labels,heights=d
    physical_refs=set(origins)
    native={(r['Reference'],r['Pin']):r['ResolvedNet'] for r in csv.DictReader((OLD/'PIN_NETS.csv').open(encoding='utf-8-sig'))}
    baseflat,baseprops,_=flatten(original,native)
    assert len(physical_refs)==25 and len(native)==81
    tech=one(lib,'technology');tech.append(read('(figureGroup POWER_TEXT (pathWidth 0) (textHeight 70))'))
    for net in ('GND','PWR_RTN'):
        lib.insert(-1,power_cell(net))
    nets={props_edif(n)['SourceNativeNet']:n for n in children(page,'net')}
    ground=nets['GND'];removed=[]
    # In 006, exactly ten AUX ground icons were emitted as three wire bars.
    # Identify only short horizontal bars associated with their existing label,
    # never actual vertical leads, pin wires, or other-net routes.
    for x,y,_ in labels['GND']:
        candidates=[]
        for f in children(ground,'figure'):
            pp=children(f,'path')
            if len(pp)!=1:continue
            pts=one(pp[0],'pointList')[1:]
            if len(pts)!=2:continue
            a,b=map(xy,pts)
            if a[1]==b[1] and a[0]<x<b[0] and y-250<=a[1]<=y and b[0]-a[0]<=500:
                candidates.append((a[1],f,a,b))
        if not candidates:continue
        candidates.sort(key=lambda c:c[0],reverse=True)
        assert len(candidates)==3 and candidates[0][0]==y,(x,y,candidates)
        for _,f,a,b in candidates:
            ground.remove(f);removed.append(dict(Net='GND',X1=a[0],Y1=a[1],X2=b[0],Y2=b[1]))
    assert len(removed)==30
    placements=[]
    for net in ('GND','PWR_RTN'):
        for idx,(x,y,_) in enumerate(labels[net],1):
            ref=f'PWR_{net}_{idx:02d}';angle=0
            # Keep glyphs clear of U100 adjacent pins and J100 NC marker.
            if (x,y)==(2150,-2650):
                nx,ny=2300,-3800
                nets[net].append(read(path([(x,y),(nx,y),(nx,ny)],'WIRE')));x,y=nx,ny
            if (x,y) in [(5100,-5950),(4800,-6050),(4800,-6250)]:angle=270
            inst=read(f'''(instance {ref} (viewRef NORMAL (cellRef R2_POWER_{net}))
             (transform (orientation R{angle}) (origin (pt {x} {y})))
             (designator "{ref}")
             (property (rename X_Value "Value") (string "{net}"))
             (property Population (string "VIRTUAL_POWER_SYMBOL"))
             (property SourceRole (string "GLOBAL_SYMBOL_NOT_A_PCB_COMPONENT")))''')
            page.append(inst)
            one(nets[net],'joined').append(read(f'(portRef P (instanceRef {ref}))'))
            placements.append(dict(Instance=ref,Net=net,X=x,Y=y,Rotation=angle,SymbolType='GLOBAL_SYMBOL'))
        # Power symbol Value now supplies the visible net name.
        sd=nets[net][1][2];sd[:]=sd[:2]
    target=OUT/'INPUT_AUX_POWER_007.edf';target.write_text(dump(tree)+'\n',encoding='ascii')
    parsed=read(target.read_text(encoding='ascii'));after=decode(parsed)
    virtual,anchor_labels=global_audit(parsed,physical_refs)
    flat,props,_=flatten(parsed,{**native,**virtual})
    assert [r for r in flat if r['Reference'] in physical_refs]==baseflat
    assert {r:p for r,p in props.items() if r in physical_refs}==baseprops
    assert {k:p for k,p in after[3].items() if k[0] in physical_refs}==pins
    display_check=copy.deepcopy(parsed);display_page=decode(display_check)[2]
    for inst in list(children(display_page,'instance')):
        if one(inst,'designator')[1] not in physical_refs:display_page.remove(inst)
    assert validate_value_displays(display_check)==validate_value_displays(original)
    for net in ('GND','PWR_RTN'):
        iface=one(one(after[1]['R2_POWER_'+net],'view'),'interface')
        assert props_edif(iface)['Value']==net
        assert one(one(iface,'symbol'),'propertyDisplay')[1]=='X_Value'
    # Original component definitions, ports, drawings and properties untouched.
    for cid,c in cells.items():
        if cid in after[1] and not children(one(c,'view'),'contents'):assert c==after[1][cid]
    assert all(x['off_grid']==0 for x in grid_stats(after).values())
    module=dict(title='INPUT_AUX_POWER_007',pins=after[3],routes=after[6],labels=anchor_labels)
    expected={k:n for k,n in {**native,**virtual}.items() if not n.startswith('unconnected-')}
    check=geometry(module,expected)
    # All thirty old wire bars removed; only J100's real lead was added.
    assert len(after[6]['GND'])==len(routes['GND'])-30+1
    # Native global semantics mismatch and open circuit must be detected.
    bad=copy.deepcopy(parsed);blib,bcells,bpage,*_=decode(bad)
    pcell=bcells['R2_POWER_PWR_RTN'];port=children(one(one(pcell,'view'),'interface'),'port')[0]
    one(next(p for p in children(port,'property') if identifier(p[1])=='IMPLICITPORTCLASS'),'string')[1]='GND'
    try:global_audit(bad,physical_refs)
    except AssertionError:pass
    else:raise AssertionError('Global domain short mutation not detected')
    bad=copy.deepcopy(module);ref=placements[0]['Instance'];x,y=bad['pins'][ref,'1'];bad['pins'][ref,'1']=(x+50,y+50)
    try:geometry(bad,expected)
    except AssertionError:pass
    else:raise AssertionError('Detached power symbol not detected')
    assert checksum(SOURCE)==original_hash
    Renderer(SOURCE).render(OUT/'BEFORE.svg').save(OUT/'BEFORE.png')
    preview=Renderer(target).render(OUT/'AFTER.svg');preview.save(OUT/'AFTER.png')
    detail=preview.crop((0,0,preview.width,round(preview.height*.55)));detail.thumbnail((1700,1100));detail.save(OUT/'DETAIL_PREVIEW.png')
    csvwrite(OUT/'POWER_SYMBOLS.csv',placements);csvwrite(OUT/'REMOVED_DECORATIVE_WIRES.csv',removed)
    csvwrite(OUT/'ORIGINAL_81_PIN_NETS.csv',baseflat)
    result=dict(status='STATIC_PASS_CAPTURE17_GLOBAL_SYMBOL_RECOGNITION_PENDING',original_components=25,original_pins=81,power_symbol_instances=len(virtual),power_symbol_cells=2,removed_decorative_wire_segments=len(removed),ground_domains_separate=True,physical_connections_unchanged=True,physical_component_definitions_unchanged=True,physical_pin_coordinates_unchanged=True,grid_mil=50,grid=grid_stats(after),drawn_geometry=check,negative_tests=['incorrect global name rejected','detached power symbol rejected'],source_sha256=original_hash,edif_sha256=checksum(target),source_unchanged=True,capture17_runtime_tested=False,reference=MANUAL,reference_limit='Legacy translator documentation; target 17.2 import configuration/runtime recognition unverified')
    (OUT/'VALIDATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    (OUT/'README_KO.md').write_text(f'''# INPUT_AUX 접지 심볼 테스트 007

006의 선 3개짜리 접지 그림을 **접속 핀이 있는 GLOBAL_SYMBOL 정의와 인스턴스**로 대체했습니다.
GND 17개, PWR_RTN 6개를 서로 다른 전원 심볼로 정의했습니다. 기존 물리 부품 25개/81핀과 부품 값·연결·좌표는 그대로입니다.

## 가져오기와 확인

1. ZIP을 풀고 `INPUT_AUX_POWER_007.edf`를 Capture 17.2의 새 프로젝트로 import합니다. 이전 006 DSN/cache를 덮어쓰지 마세요.
2. 이전에 정상 로딩된 import 설정을 사용하고 그리드는 0.050 inch / 50 mil로 유지합니다.
3. C200 아래 GND를 클릭합니다. **선 3개가 따로 잡히지 않고 심볼 전체가 선택**되어야 합니다.
4. 선택한 객체가 일반 부품이 아닌 **전원 심볼로 인식되는지**, 접지 이름을 확인/편집할 수 있는지 확인하세요. 모양이 한 덩어리인 것만으로 합격은 아닙니다.
5. 복사본에서 심볼을 이동했다가 undo하고, 원점 접속점에 배선을 붙여 봅니다. 원점과 기존 부품 핀은 50 mil 그리드에 있습니다.
6. GND와 PWR_RTN이 서로 다른 넷인지 net highlighting/export netlist로 확인합니다. U100.9는GND, U100.6/8/17은PWR_RTN입니다.
7. 새 접지 객체가 PCB 부품/BOM 또는 annotation 대상이 되면 **native power-symbol 인식 실패**입니다. 해당 DSN을 제작에 사용하지 말고 import 로그와 객체 속성 종류를 알려주세요.

## 실제 변경

- AUX의 가짜 접지 배선 30개(10곳 × 3개)를 삭제했습니다. 실제 전기적 wire는 유지했습니다.
- INPUT 측 label-only 접지도 포함해 총23개의 접지 심볼을 배치했습니다.
- 심볼 몸체의 선은 cell 내부 GRAPHIC이며 페이지의 WIRE가 아닙니다.
- `ORCADVIEWTYPE=GLOBAL_SYMBOL`, 접속 port의 `IMPLICITPORTCLASS`를 사용했습니다. GND와PWR_RTN은 별도 cell/name/class입니다.
- `joined/portRef`에도 접속을 명시했습니다. 전원 심볼은 실물 부품 추가가 아닙니다.
- J100 아래 기호와NC표시가 겹치지 않도록 GND stub을 오른쪽150mil, 아래1150mil 우회 연장했습니다. 물리 부품과 핀 좌표는 바꾸지 않았습니다.

## 검증 범위와 한계

실제 출력 EDIF 재파싱 → 기존81핀 넷·부품 속성·핀 좌표 비교, 전원접속23핀 검사, 그리드/배선 검사, 잘못된접지이름/단선 검출을 수행했습니다.
**이 PC에서는 Capture 17.2 실행 검증을 하지 못했습니다.** EDIF의 심볼 타입 정보를 넣은 것과 Capture가 실제 native power object로 인식한 것은 구분합니다. 인식 여부가 이번 회사 PC 테스트의 핵심입니다.
인식에 실패하면 반복 추측으로 전체 회로를 변환하지 않고, 회사 Capture에서 기본GND 하나와 PWR_RTN 하나를 배치한 비보안 테스트 도면의 graphical EDIF export 또는 해당 importer 설정을 기준으로 맞춥니다.

## 비교 자료

- `COMPARE.html`: 기존/수정 EDIF 자체 렌더링(실제 Capture 화면 아님)
- `POWER_SYMBOLS.csv`: 23개 객체의 net/좌표
- `REMOVED_DECORATIVE_WIRES.csv`: 제거한 모양용 배선30개
- `ORIGINAL_81_PIN_NETS.csv`: 비교용 원래 핀 연결
- `VALIDATION.json`: 이번 검증과 hash

## 형식 근거

[EDIF-to-Capture translator manual]({MANUAL})의 Special Considerations for EDIF에 전원 심볼 타입 및 implicit global 연결 속성이 설명되어 있습니다. 이는 구형 translator 문서이므로 17.2의 실제 인식은 별도 확인해야 합니다. 외부 문서/설치 파일을 패키지에 복제하지 않았습니다.
''',encoding='utf-8')
    shutil.copyfile(OUT/'README_KO.md',OUT/'README_KO.txt')
    (OUT/'COMPARE.html').write_text('''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>INPUT AUX 전원 심볼 테스트007</title><style>body{font:16px/1.7 system-ui;margin:25px;background:#f2f6fa;color:#173247}img{width:100%;background:white;border:1px solid #abc}button{padding:10px;margin:5px}a{color:#17658f}.note{padding:14px;background:#fff1d5}</style><h1>INPUT_AUX · 접지 심볼 테스트007</h1><p>GND17개 + PWR_RTN6개. 선 그림을 접속 핀이 있는 GLOBAL_SYMBOL 객체로 교체했습니다. 기존25개 부품/81핀/50mil 그리드는 유지했습니다.</p><p class="note">Capture17.2에서 정식 전원 심볼로 인식하는지 확인이 필요합니다. 아래는 EDIF 자체 렌더링이며 실제 Capture 캡처가 아닙니다.</p><p><a href="INPUT_AUX_POWER_007.edf">EDIF</a> · <a href="README_KO.txt">테스트 순서</a> · <a href="VALIDATION.json">검증 결과</a></p><button onclick="document.querySelector('img').src='AFTER.svg'">007 전원 심볼</button><button onclick="document.querySelector('img').src='BEFORE.svg'">006 기존 선 그림</button><img src="AFTER.svg" alt="접지 심볼 교체 후 INPUT AUX 회로"></html>''',encoding='utf-8')
    with zipfile.ZipFile(ROOT/'R2_Capture17_InputAux_Power_007.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in OUT.iterdir():
            if f.is_file():z.write(f,OUT.name+'/'+f.name)
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
