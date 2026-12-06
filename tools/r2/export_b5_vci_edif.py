"""Single-sheet graphical EDIF pilot. Does not modify the KiCad source.

Capture 17.2 import must be tested on the receiving PC. This is not a DSN writer.
"""
from pathlib import Path
import collections, csv, hashlib, json, math, re, shutil
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'R2_CAPTURE_PILOT_B5_VCI'
SRC = ROOT / 'R2_REPAIRED_008/B5_VCI.kicad_sch'

def parse(s):
    stack = []; result = []
    for t in re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', s):
        if t == '(':
            a = []
            (stack[-1] if stack else result).append(a); stack.append(a)
        elif t == ')':
            assert stack, 'unexpected closing parenthesis'
            stack.pop()
        else:
            stack[-1].append(json.loads(t) if t.startswith('"') else t)
    assert not stack and len(result) == 1
    return result[0]

def children(a, k): return [x for x in a if isinstance(x, list) and x and x[0] == k]
def one(a, k):
    v = children(a, k); assert len(v) == 1, (k, len(v)); return v[0]
def props(a): return {x[1]: x[2] for x in children(a, 'property')}
def q(s):
    assert all(32 <= ord(c) < 127 for c in s), repr(s)
    assert '"' not in s and '%' not in s
    return '"' + s + '"'
def u(n): return round(float(n) / .0254)  # mil, exact original 50/100 mil grid
def xy(a): return (u(a[1]), u(a[2]))
def pt(p): return f'(pt {p[0]} {p[1]})'
def disp(p, size='TEXT', justify='CENTERLEFT'):
    return f'(display {size} (justify {justify}) (origin {pt(p)}))'
def ann(s, p, style='TEXT'):
    return f'(annotate (stringDisplay {q(s)} {disp(p, style)}))'
def path(points, style='GRAPHIC'):
    return f'(figure {style} (path (pointList {" ".join(pt(p) for p in points)})))'
def write_csv(name, fields, rows):
    with (OUT/name).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fields); w.writeheader(); w.writerows(rows)
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    OUT.mkdir(exist_ok=True)
    before = {str(p.relative_to(ROOT)): digest(p) for p in (ROOT/'R2_REPAIRED_008').rglob('*') if p.is_file()}
    a = parse(SRC.read_text(encoding='utf-8'))
    libs = {x[1]: x for x in children(one(a, 'lib_symbols'), 'symbol')}
    instances = {props(x)['Reference']: x for x in children(a, 'symbol')}
    native = ET.parse(OUT/'evidence/fresh_netlist.xml').getroot()
    graph = {}; netnodes = collections.defaultdict(list)
    for n in native.findall('./nets/net'):
        for x in n.findall('node'):
            if x.get('ref') in instances:
                key = (x.get('ref'), x.get('pin'))
                assert key not in graph
                graph[key] = n.get('name'); netnodes[n.get('name')].append(key)
    nc = {k: v for k, v in graph.items() if v.startswith('unconnected-')}
    assert not nc, 'Implement explicit NC migration before extending this exporter'
    model = json.loads((ROOT/'R2_REPAIRED_008/source_contract.json').read_text(encoding='utf-8'))
    contract = {c['ref']: c for c in model['components'] if c['ref'] in instances}
    assert len(contract) == len(instances)
    # Fresh native and approved contract must agree, independently of EDIF generation.
    for ref, c in contract.items():
        for pin in c['pins']:
            assert graph[(ref, str(pin['number']))].split('/')[-1] == pin['net'], (ref, pin)
    names = {n: n.split('/')[-1] for n in netnodes}
    assert len(set(names.values())) == len(names)
    labels = children(a, 'label') + children(a, 'global_label')
    wirelist = children(a, 'wire')
    # Trace the source drawing (including labels), then compare every pin to native export.
    parent = {}
    def find(p):
        parent.setdefault(p,p)
        if parent[p] != p: parent[p] = find(parent[p])
        return parent[p]
    def union(p,r): parent[find(p)] = find(r)
    for w in wirelist:
        ends = [xy(x) for x in one(w, 'pts')[1:]]; assert len(ends) == 2
        union(*ends)
    labelmap = {}
    for l in labels:
        loc = find(xy(one(l,'at')))
        assert loc not in labelmap or labelmap[loc] == l[1]
        labelmap[loc] = l[1]
    libids = {name: 'PART'+str(i) for i,name in enumerate(libs,1)}
    ports = {}; coordinates = {}; cells = []
    for name, lib in libs.items():
        graphics = []; pdefs = []; portdata = {}
        for sub in children(lib,'symbol'):
            for g in sub[2:]:
                if not isinstance(g,list): continue
                if g[0] == 'rectangle':
                    graphics.append(f'(figure GRAPHIC (rectangle {pt(xy(one(g,"start")))} {pt(xy(one(g,"end")))}))')
                elif g[0] == 'polyline':
                    graphics.append(path([xy(p) for p in one(g,'pts')[1:]]))
                elif g[0] == 'pin':
                    num = one(g,'number')[1]; pn = one(g,'name')[1]
                    at = one(g,'at'); p = xy(at); angle = float(at[3]); length = u(one(g,'length')[1])
                    end = (p[0]+round(math.cos(math.radians(angle))*length),p[1]+round(math.sin(math.radians(angle))*length))
                    direction = {'input':'INPUT','power_in':'INPUT','power_out':'OUTPUT','open_collector':'OUTPUT'}.get(g[1],'INOUT')
                    pdefs.append(f'(port (rename P{num} {q(num)}) (direction {direction}) (designator {q(num)}) (property PinName (string {q(pn)})) (property KiCadPinType (string {q(g[1])})))')
                    graphics.append(f'(portImplementation P{num} (connectLocation (figure GRAPHIC (dot {pt(p)}))) {path([p,end])})')
                    portdata[num] = (pn,p,g[1])
                    if len(children(sub,'pin')) > 2:
                        graphics.append(ann(num,((p[0]+end[0])//2,(p[1]+end[1])//2+35),'SMALL'))
                        tx = end[0]+40 if end[0] > p[0] else end[0]-40
                        justify = 'CENTERLEFT' if end[0] > p[0] else 'CENTERRIGHT'
                        graphics.append(f'(annotate (stringDisplay {q(pn)} {disp((tx,end[1]),"SMALL",justify)}))')
            assert all(g[0] in {'pin','rectangle','polyline'} for g in sub[2:] if isinstance(g,list))
        exemplar=next(inst for inst in instances.values() if one(inst,'lib_id')[1]==name)
        ex,ey=xy(one(exemplar,'at'))
        for prop in children(exemplar,'property'):
            if prop[1] in ('Reference','Value'):
                px,py=xy(one(prop,'at'))
                effects=one(prop,'effects')
                justify='CENTERLEFT' if children(effects,'justify') else 'CENTERCENTER'
                location=disp((px-ex,ey-py),'TEXT',justify)
                graphics.append(f'(keywordDisplay instance {location})' if prop[1]=='Reference' else f'(propertyDisplay Value {location})')
        ports[name] = portdata
        cells.append(f'(cell {libids[name]} (cellType GENERIC) (view NORMAL (viewType SCHEMATIC) (interface {" ".join(pdefs)} (symbol {" ".join(graphics)}))))')
    items = []; pinrows=[]; propertyrows=[]
    for ref, inst in instances.items():
        pr = props(inst); at = one(inst,'at'); ix,iy = xy(at)
        assert float(at[3]) == 0 and not children(inst,'mirror'), 'unsupported rotation'
        lid = one(inst,'lib_id')[1]
        pd = [f'(property Value (string {q(pr["Value"])}))']
        for key in ('Population','Footprint','MPN','Manufacturer','Note','DesignStatus'):
            val = pr.get(key,'')
            if val.isascii(): pd.append(f'(property {"SourceFootprint" if key == "Footprint" else key} (string {q(val)}))')
        pd.append(f'(property DNP (string {q(one(inst,"dnp")[1])}))')
        items.append(f'(instance {ref} (viewRef NORMAL (cellRef {libids[lid]})) (transform (origin (pt {ix} {-iy}))) (designator {q(ref)}) {" ".join(pd)})')
        for num,(pn,(px,py),typ) in ports[lid].items():
            coordinate = (ix+px,iy-py)
            net = graph[(ref,num)]
            assert labelmap[find(coordinate)] == names[net], (ref,num,net)
            coordinates[(ref,num)] = (coordinate[0],-coordinate[1])
            pinrows.append(dict(Reference=ref,Pin=num,PinName=pn,KiCadNet=net,CaptureNet=names[net],Population=pr['Population']))
        propertyrows.append({'Reference':ref,**{k:pr.get(k,'') for k in ('Value','Population','MPN','Manufacturer','Footprint','Rating','Note')}})
    for i,(net,nodes) in enumerate(sorted(netnodes.items()),1):
        display = ''.join(disp((xy(one(l,'at'))[0],-xy(one(l,'at'))[1]),'NETTEXT') for l in labels if l[1] == names[net])
        joined = ' '.join(f'(portRef P{pin} (instanceRef {ref}))' for ref,pin in nodes)
        wires=[]
        for w in wirelist:
            ps=[xy(p) for p in one(w,'pts')[1:]]
            if labelmap[find(ps[0])] == names[net]: wires.append(path([(x,-y) for x,y in ps],'WIRE'))
        items.append(f'(net (rename N{i} (stringDisplay {q(names[net])} {display})) (joined {joined}) {" ".join(wires)})')
    for t in children(a,'text'):
        x,y=xy(one(t,'at')); items.append('(commentGraphics '+ann(t[1],(x,-y),'SMALL')+')')
    items.append('(commentGraphics '+ann('EDIF IMPORT PILOT - R2-008 - verify in Capture 17.2 before use',(600,-11200),'TEXT')+')')
    tech='(technology (numberDefinition (scale 1 (e 254 -7) (unit DISTANCE))) '+ ' '.join(f'(figureGroup {n} (pathWidth {w}) (textHeight {h}))' for n,w,h in [('GRAPHIC',6,50),('WIRE',0,50),('TEXT',0,50),('SMALL',0,40),('NETTEXT',0,50)])+')'
    top='(cell B5_VCI (cellType GENERIC) (view SCHEMATIC (viewType SCHEMATIC) (interface) (contents (page PAGE1 (pageSize (rectangle (pt 0 -11693) (pt 16535 0)))\n'+'\n'.join(items)+'))))'
    edif='(edif B5_VCI_PILOT (edifVersion 2 0 0) (edifLevel 0) (keywordMap (keywordLevel 0))\n(library DDI_PILOT (edifLevel 0) '+tech+'\n'+'\n'.join(cells)+'\n'+top+')\n(design B5_VCI_PILOT (cellRef B5_VCI (libraryRef DDI_PILOT))))\n'
    (OUT/'B5_VCI.edf').write_text(edif,encoding='ascii')
    # Read emitted file back and reconstruct its pin/net graph, values and population.
    tree=parse((OUT/'B5_VCI.edf').read_text()); lib=one(tree,'library')
    top2=next(c for c in children(lib,'cell') if c[1]=='B5_VCI')
    page=one(one(one(top2,'view'),'contents'),'page')
    reverse={v:k for k,v in names.items()}; exported={}
    for net in children(page,'net'):
        n=reverse[net[1][2][1]]
        for pr in one(net,'joined')[1:]:
            key=(one(pr,'instanceRef')[1],pr[1][1:]); assert key not in exported
            exported[key]=n
    assert exported==graph
    for inst in children(page,'instance'):
        ep={p[1]:one(p,'string')[1] for p in children(inst,'property')}
        srcpr=props(instances[inst[1]])
        assert ep['Value']==srcpr['Value'] and ep['Population']==srcpr['Population']
        assert ep['DNP']==one(instances[inst[1]],'dnp')[1]
    assert len(children(page,'instance'))==len(instances)
    assert len(instances)<60 and len(netnodes)<75
    write_csv('PIN_NET_CHECK.csv',list(pinrows[0]),pinrows)
    write_csv('PART_PROPERTIES_UTF8.csv',list(propertyrows[0]),propertyrows)
    (OUT/'source').mkdir(exist_ok=True)
    shutil.copy2(SRC,OUT/'source/B5_VCI.kicad_sch')
    assert before=={str(p.relative_to(ROOT)):digest(p) for p in (ROOT/'R2_REPAIRED_008').rglob('*') if p.is_file()}
    result={'status':'PASS_LOCAL_COMPARISON_CAPTURE_IMPORT_NOT_TESTED','parts':len(instances),'nets':len(netnodes),'pins':len(graph),'wires':len(wirelist),'labels':len(labels),'pages':1,'source_files_unchanged':len(before),'source_sha256':digest(SRC),'edif_sha256':digest(OUT/'B5_VCI.edf'),'checks':['source drawing pin/label connectivity vs fresh KiCad native netlist','fresh native vs approved contract','reparsed EDIF pin/net graph vs fresh native','Value, Population and DNP preserved','Lite part/net count','source hashes unchanged'],'limitations':['Capture 17.2 import, symbol appearance and exported Capture netlist NOT tested','CIS database, PCB footprint binding and simulation models not migrated','Non-ASCII properties retained verbatim in UTF-8 CSV rather than legacy EDIF strings','Global/local net scope flattened for this one-sheet pilot; not a multi-sheet converter','EDIF electrical directions cannot fully represent KiCad ERC pin classes; original classes stored as KiCadPinType']}
    (OUT/'VALIDATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__': main()
