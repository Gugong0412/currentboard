"""Fix V12 EDIF import order and Rating escapes, with strict page-local checks."""
import collections, hashlib, json, re
from pathlib import Path

power = re.compile(r'\(instance\nPWR_\w+\n(?:.*\n){5}\(property SourceRole \(string "GLOBAL_SYMBOL_NOT_A_PCB_COMPONENT"\)\)\)\n')
rating = re.compile(r'(\(property \(rename X_Rating "Rating"\) \(string "(?:6\.8|3\.4|5)R 0\.1)%(?= 25ppm/C )')

def parse(text):
    stack = [[]]
    for token in re.findall(r'"[^"]*"|[()]|[^\s()"]+', text):
        if token == '(':
            stack.append([])
        elif token == ')':
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(token)
    [[root]] = stack
    return root

def children(x, key):
    return [n for n in x if isinstance(n,list) and n[0]==key]

def one(x, key):
    item, = children(x, key)
    return item

def ident(x):
    return x[1] if isinstance(x,list) else x

def audit(root):
    ports = {}
    totals = collections.Counter()
    grounds = collections.Counter()
    for cell in children(one(root,'library'),'cell'):
        view = one(cell,'view')
        ports[cell[1]] = {ident(x[1]) for x in children(one(view,'interface'),'port')}
        for content in children(view,'contents'):
            for page in children(content,'page'):
                totals['pages'] += 1
                instances = {}
                used = collections.Counter()
                for node in page[1:]:
                    if node[0]=='instance':
                        name = node[1]
                        assert name not in instances
                        instances[name] = one(one(node,'viewRef'),'cellRef')[1]
                        totals['instances'] += 1
                    if node[0]!='net': continue
                    for ref in children(one(node,'joined'),'portRef'):
                        if len(ref)==2:
                            assert ref[1] in ports[cell[1]]
                            continue
                        name = one(ref,'instanceRef')[1]
                        target = instances[name]
                        assert ref[1] in ports[target], ref
                        totals['resolved_instance_pin_refs'] += 1
                        if name.startswith('PWR_'):
                            domain=target.removeprefix('R2_POWER_')
                            assert ref[1]=='P' and ident(node[1])=='X_'+domain
                            used[name]+=1
                            grounds[domain]+=1
                assert used==collections.Counter(k for k in instances if k.startswith('PWR_'))
    assert grounds==dict(GND=240,GND_F1=18,GND_F2=17,USB_GND=12)
    assert totals==dict(pages=18,instances=710,resolved_instance_pin_refs=1748),totals
    return dict(totals,grounds=dict(grounds))

def canonical(root):
    for cell in children(one(root,'library'),'cell'):
        for content in children(one(cell,'view'),'contents'):
            for page in children(content,'page'):
                page[2:]=sorted(page[2:],key=lambda n: 0 if n[0]=='instance' else 1)
    return root

def fix(p):
    src=p.read_text(encoding='utf8')
    parts=src.split('(page\n')
    for i in range(1,len(parts)):
        chunk=parts[i]
        power_nodes=power.findall(chunk)
        if not power_nodes: continue
        chunk=power.sub('',chunk)
        at=chunk.index('(net\n')
        parts[i]=chunk[:at]+''.join(power_nodes)+chunk[at:]
    text,n=rating.subn(r'\g<1>%37%','(page\n'.join(parts))
    assert n in (0,4) and text.count('%37%')==7 and '%' not in text.replace('%37%','')
    tree=parse(text)
    report=audit(tree)
    assert canonical(parse(src.replace('%37%','%')))==canonical(parse(text.replace('%37%','%')))
    assert power.findall(src)==power.findall(text)
    assert len(re.findall(r'\(instanceRef\s+',text))==1748
    data=text.replace('\n','\r\n').encode('utf8')
    p.write_bytes(data)
    report.update(semantic_diff_after_order_and_percent_normalization=0,
                  rating_escapes=4,sha256=hashlib.sha256(data).hexdigest(),
                  capture_import='pending',capture_drc='pending')
    print(report)
    Path('checks/IMPORT_CHECK.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    fix(Path('Capture/R2_COMPACT_017_V12.edf'))
