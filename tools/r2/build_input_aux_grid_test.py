"""Create a separate INPUT_AUX Capture 50 mil grid trial; no circuit edits."""
import bisect, collections, copy, csv, json, math, sys, zipfile
from pathlib import Path
from build_capture_integrated import read, dump, flatten, props_edif
from build_capture_consolidated import walk_nodes, transform_points, geometry
from export_capture_all import ROOT, children, one, identifier, rotate, checksum
from capture_value_display import validate_value_displays
from render_capture_reference import Renderer

SOURCE=ROOT/'R2_CAPTURE_CONSOLIDATED_005/edif/P01_INPUT_AUX.edf'
OUT=ROOT/'R2_CAPTURE_INPUT_AUX_GRID_006'
GRID=50 # 1 EDIF unit = 0.001 inch, per DISTANCE scale.
def xy(node):return tuple(map(int,node[1:]))
def pos(imp):return one(one(one(one(imp,'connectLocation'),'figure'),'dot'),'pt')
def decode(tree):
    lib=one(tree,'library');cells={identifier(c[1]):c for c in children(lib,'cell')}
    page=one(one(one(cells[one(one(tree,'design'),'cellRef')[1]],'view'),'contents'),'page')
    heights={f[1]:int(one(f,'textHeight')[1]) for f in children(one(lib,'technology'),'figureGroup')}
    pins={};local={};origins={};routes=collections.defaultdict(list);labels=collections.defaultdict(list)
    for inst in children(page,'instance'):
        ref=one(inst,'designator')[1];tr=one(inst,'transform');o=xy(one(one(tr,'origin'),'pt'));angle=int(one(tr,'orientation')[1][1:]);origins[ref]=o
        iface=one(one(cells[one(one(inst,'viewRef'),'cellRef')[1]],'view'),'interface')
        for imp in children(one(iface,'symbol'),'portImplementation'):
            num=one(next(p for p in children(iface,'port') if identifier(p[1])==imp[1]),'designator')[1]
            p=xy(pos(imp));local[ref,num]=p;q=rotate(p,angle);pins[ref,num]=(o[0]+q[0],o[1]+q[1])
    for net in children(page,'net'):
        n=props_edif(net)['SourceNativeNet']
        for fig in children(net,'figure'):
            for pat in children(fig,'path'):routes[n].append([xy(p) for p in one(pat,'pointList')[1:]])
        for d in children(net[1][2],'display'):
            x,y=xy(one(one(d,'origin'),'pt'));labels[n].append((x,y-heights[d[1]],one(d,'justify')[1]))
    return lib,cells,page,pins,local,origins,routes,labels,heights
def grid_stats(d):
    _,_,_,pins,local,origins,routes,labels,_=d
    groups={'absolute_pins':list(pins.values()),'symbol_pin_offsets':list(local.values()),'instance_origins':list(origins.values()),'wire_vertices':[p for ps in routes.values() for path in ps for p in path],'label_anchors':[(x,y) for ls in labels.values() for x,y,*_ in ls]}
    return {k:{'total':len(ps),'off_grid':sum(x%GRID!=0 or y%GRID!=0 for x,y in ps)} for k,ps in groups.items()}
def axis_map(values):
    vals=sorted(set(values)|{0});mp={0:0}
    prev=0
    for v in [v for v in vals if v>0]:mp[v]=max(prev+GRID,round(v/GRID)*GRID);prev=mp[v]
    prev=0
    for v in reversed([v for v in vals if v<0]):mp[v]=min(prev-GRID,round(v/GRID)*GRID);prev=mp[v]
    def apply(v):
        if v in mp:return mp[v]
        i=bisect.bisect_left(vals,v)
        if i==0:return round(mp[vals[0]]+v-vals[0])
        if i==len(vals):return round(mp[vals[-1]]+v-vals[-1])
        a,b=vals[i-1:i+1];return round(mp[a]+(mp[b]-mp[a])*(v-a)/(b-a))
    return apply,mp
def csvwrite(file,rows):
    with file.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    OUT.mkdir(exist_ok=True);before=checksum(SOURCE)
    tree=read(SOURCE.read_text(encoding='ascii'));original=copy.deepcopy(tree);d=decode(tree)
    lib,cells,page,pins,local,origins,routes,labels,heights=d
    refs=set(origins)
    rows=list(csv.DictReader((ROOT/'R2_CAPTURE_CONSOLIDATED_005/checks/FLATTENED_PIN_NETS.csv').open(encoding='utf-8-sig')))
    native={(r['Reference'],r['Pin']):r['ResolvedNet'] for r in rows if r['Reference'] in refs}
    baseflat,baseprops,_=flatten(original,native)
    assert len(refs)==25 and len(native)==81
    points=list(pins.values())+list(origins.values())+[p for ps in routes.values() for path in ps for p in path]+[(x,y) for ls in labels.values() for x,y,*_ in ls]
    # An injective monotone coordinate mapping preserves separate orthogonal tracks.
    # Never independently round pin ends and wires or collapse distinct coordinates.
    assert all(a[0]==b[0] or a[1]==b[1] for ps in routes.values() for path in ps for a,b in zip(path,path[1:])), 'Non-orthogonal input must be handled explicitly'
    mx,xmap=axis_map([p[0] for p in points]);my,ymap=axis_map([p[1] for p in points])
    mapped=lambda x,y:(mx(x),my(y))
    for inst in children(page,'instance'):
        ref=one(inst,'designator')[1];tr=one(inst,'transform');ox,oy=origins[ref];nx,ny=mapped(ox,oy);angle=int(one(tr,'orientation')[1][1:])
        iface=one(one(cells[one(one(inst,'viewRef'),'cellRef')[1]],'view'),'interface')
        def xf(x,y):
            a,b=rotate((x,y),angle);return (mx(ox+a)-nx,my(oy+b)-ny)
        # Preserve passive symbol proportions instead of squeezing a capacitor's
        # plate spacing or reference/value gap through a nonlinear axis map.
        pp=[p for k,p in pins.items() if k[0]==ref]
        if len(pp)==2:
            a,b=pp;ta=mapped(*a);tb=mapped(*b)
            vx,vy=b[0]-a[0],b[1]-a[1];wx,wy=tb[0]-ta[0],tb[1]-ta[1]
            den=vx*vx+vy*vy;real=(vx*wx+vy*wy)/den;imag=(vx*wy-vy*wx)/den
            def xf(x,y):
                px,py=rotate((x,y),angle);px+=ox-a[0];py+=oy-a[1]
                return (round(ta[0]+real*px-imag*py)-nx,round(ta[1]+imag*px+real*py)-ny)
        transform_points(iface,xf)
        one(one(tr,'origin'),'pt')[1:]=[str(nx),str(ny)];one(tr,'orientation')[1]='R0'
    # Transform page graphics and wires, while instance cells were handled above.
    for item in page[2:]:
        if item[0]!='instance':transform_points(item,mapped)
    # Net labels are represented with a text baseline above their electrical anchor.
    for old,new in zip(children(decode(original)[2],'net'),children(page,'net')):
        for od,nd in zip(children(old[1][2],'display'),children(new[1][2],'display')):
            x,y=xy(one(one(od,'origin'),'pt'));anchor=mapped(x,y-heights[od[1]])
            height=max(GRID,round(heights[nd[1]]/GRID)*GRID)
            fg=next(f for f in children(one(lib,'technology'),'figureGroup') if f[1]==nd[1])
            one(fg,'textHeight')[1]=str(height)
            one(one(nd,'origin'),'pt')[1:]=[str(anchor[0]),str(anchor[1]+height)]
    for u in children(one(lib,'technology'),'userData'):
        if u[1]=='GRIDRESOLUTION':one(u,'integer')[1:]=['50','50']
    target=OUT/'INPUT_AUX_GRID_006.edf';target.write_text(dump(tree)+'\n',encoding='ascii')
    parsed=read(target.read_text(encoding='ascii'));after=decode(parsed)
    flat,props,count=flatten(parsed,native);assert flat==baseflat and props==baseprops
    assert validate_value_displays(parsed)==validate_value_displays(original)
    for cid,c in cells.items():
        assert children(one(one(c,'view'),'interface'),'port')==children(one(one(decode(original)[1][cid],'view'),'interface'),'port')
    assert all(x['off_grid']==0 for x in grid_stats(after).values())
    assert all(all(v%GRID==0 for v in xy(one(one(d,'origin'),'pt'))) for n in children(after[2],'net') for d in children(n[1][2],'display'))
    expected={k:n for k,n in native.items() if not n.startswith('unconnected-')}
    module=dict(title='INPUT_AUX_GRID_006',pins=after[3],routes=after[6],labels=after[7])
    geometric=geometry(module,expected)
    # Negative controls: the checker must reject an off-grid pin and a short.
    broken=copy.deepcopy(module);k=next(iter(expected));x,y=broken['pins'][k];broken['pins'][k]=(x+1,y+1)
    try:geometry(broken,expected)
    except AssertionError:pass
    else:raise AssertionError('Disconnected pin not detected')
    broken=copy.deepcopy(module);keys=list(expected);a=keys[0];b=next(k for k in keys if expected[k]!=expected[a]);broken['routes'][expected[a]].append([broken['pins'][a],broken['pins'][b]])
    try:geometry(broken,expected)
    except AssertionError:pass
    else:raise AssertionError('Short not detected')
    assert checksum(SOURCE)==before
    csvwrite(OUT/'PIN_GRID_BEFORE_AFTER.csv',[dict(Reference=k[0],Pin=k[1],Net=native[k],OldX=pins[k][0],OldY=pins[k][1],NewX=after[3][k][0],NewY=after[3][k][1]) for k in pins])
    csvwrite(OUT/'PIN_NETS.csv',flat)
    (OUT/'AXIS_MAP.json').write_text(json.dumps({'x':xmap,'y':ymap},indent=2),encoding='utf-8')
    result=dict(status='STATIC_PASS_CAPTURE_17_2_IMPORT_AND_EDIT_TEST_PENDING',grid_mil=50,parts=len(props),pins=len(flat),pages=count,before=grid_stats(d),after=grid_stats(after),connectivity_unchanged=True,properties_unchanged=True,port_definitions_unchanged=True,value_displays_unchanged=True,drawn_geometry=geometric,negative_controls=['disconnected pin rejected','different net short rejected'],source_sha256=before,output_sha256=checksum(target),source_unchanged=True)
    (OUT/'VALIDATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    Renderer(SOURCE).render(OUT/'BEFORE.svg').save(OUT/'BEFORE.png')
    Renderer(target).render(OUT/'AFTER.svg').save(OUT/'AFTER.png')
    (OUT/'COMPARE.html').write_text('''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>INPUT AUX 그리드 테스트 006</title><style>body{font:16px/1.7 system-ui;margin:30px;background:#f3f6fa;color:#173247}img{width:100%;background:white;border:1px solid #aab}a{color:#12658a}section{margin:30px 0}code{background:#dde8ef}button{padding:10px;margin:4px}</style><h1>INPUT_AUX · 50 mil 그리드 테스트</h1><p>B1+B2 25개 부품, 81핀. 전기적 연결·부품 값·실장 여부는 유지했습니다. 아래 이미지는 EDIF 자체 렌더링이며 실제 Capture 화면은 아닙니다.</p><p><a href="INPUT_AUX_GRID_006.edf">테스트 EDIF</a> · <a href="README_KO.txt">Capture 테스트 순서</a> · <a href="VALIDATION.json">검증 결과</a> · <a href="PIN_GRID_BEFORE_AFTER.csv">핀 좌표 전후 표</a></p><button onclick="document.querySelector('#drawing').src='AFTER.svg'">수정 후</button><button onclick="document.querySelector('#drawing').src='BEFORE.svg'">기존 005</button><p>축 좌표를 순서 보존하여 50 mil에 맞췄습니다. 임의 반올림으로 서로 다른 배선/핀을 합치지 않았습니다. Capture에서 기존 프로젝트를 덮어쓰지 말고 새 프로젝트로 테스트하세요.</p><img id="drawing" src="AFTER.svg" alt="INPUT AUX 그리드 정렬 후 회로"></html>''',encoding='utf-8')
    (OUT/'README_KO.txt').write_text('''INPUT_AUX 그리드 테스트 006 — B1+B2만 포함

1. ZIP을 별도 폴더에 풀고 INPUT_AUX_GRID_006.edf를 Capture 17.2의 기존 EDIF import 절차로 새 프로젝트에 가져옵니다.
2. 기존 005 프로젝트/cache를 덮어쓰지 마세요. VCI 및 나머지 11페이지는 변경하지 않았습니다.
3. 1 EDIF unit=1 mil이며 pin/placement/wire 기준을 50 mil(0.050 inch)로 통일했습니다. Import 설정에 최소 pin-to-pin spacing을 묻는 경우 0.050 inch를 사용합니다. 페이지 배선의 snap-to-grid를 켜고 50 mil 배선 그리드로 확인하세요. 표시 격자와 실제 배선 snap은 구분합니다.
4. U100/U200, J100, 저항/커패시터 핀에서 새 wire를 시작하고 끝내 보세요. 부품을 먼저 옮기지 않아도 붙는지 확인합니다. 테스트 배선은 확인 후 undo합니다. 필요하면 테스트 복사본에서 기존 짧은 wire 하나를 지우고 같은 두 핀을 재연결합니다.
5. 겉으로 닿는지만 보지 말고 net highlighting, DRC 및 export netlist에서 핀 연결을 확인하세요. DRC 전체 0은 보장하지 않습니다(미사용 핀 등 별도).
6. 확인할 대표 연결: J100.1→U100.1/2(VIN_12V_RAW), U100.15/16→U200.10/11/12(VIN_12V_PROT), U200.1/2/3→L200 입력(SW), L200 출력→AUX_5V, U200.5→분압 FB. PWR_RTN과 GND는 서로 다른 넷입니다.
7. 문제가 남으면 해당 Ref/pin, Import 경고 원문, 설정한 배선 그리드를 알려주세요. 회사 자료는 필요하지 않고 이 테스트 회로 부분만 있으면 됩니다. 가능하면 Capture에서 이 테스트 페이지의 netlist를 export하여 비교합니다.

변경: 심볼 핀 위치, 배치 위치, 배선 점, label anchor를 동일 그리드에 정렬. 좌표축 순서를 보존하고 다른 좌표는 합치지 않음. 전기적 net membership, Value, MPN, DNP, port 정의 그대로 유지.
검증: 실제 출력 EDIF 재파싱 후 원본 81핀 net 비교, pin/placement/wire grid 검사, 도형 연결/단락 검사, 음성 대조(의도적 단선/단락 검출).
한계: 실제 Capture 17.2 import·편집·DSN netlist는 회사 PC 확인 전입니다. AFTER.svg/png는 자체 EDIF 렌더링입니다.
''',encoding='utf-8')
    with zipfile.ZipFile(ROOT/'R2_Capture17_InputAux_Grid_006.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in OUT.iterdir():
            if f.is_file():z.write(f,OUT.name+'/'+f.name)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
