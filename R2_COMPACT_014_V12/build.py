import re,csv,collections,json
from pathlib import Path
p=Path('Capture/R2_COMPACT_017_V12.edf')
s=next(Path('../R2_COMPACT_014_V11/Capture').glob('*.edf')).read_text()
start,*allcells=s.split('(cell\n')
cells=[x for x in allcells if '(viewRef' not in x]
body=''.join('(cell\n'+x for x in allcells if '(viewRef' in x)
def pts(x):
 return {k:(int(a),int(b)) for k,a,b in re.findall(r'\(portImplementation\s+(\w+)\s+\(connectLocation\s+\(figure \w+ \(dot \(pt (-?\d+) (-?\d+)',x)}
def pins(x):
 return re.findall(r'\(port\s+\(rename (\w+) "[^"]+"\)\s+\(direction (\w+)\)\s+\(designator "([^"]+)"\)\s+\(property [^\n]+?PinName"\) \(string "([^"]*)"\)\)\s+\(property [^\n]+?KiCadPinType"\) \(string "(\w+)',x)
def pos(x):
 return next(iter(pts(x).values()),(0,0))
def diff(a,b): return tuple(x-y for x,y in zip(a,b))
def val(x):return re.search(r'X_Value "Value"\) \(string "([^"]*)"',x)[1]
def prefix(r):return re.match('[A-Z]+',r)[0]
groups=collections.defaultdict(list)
old={}; others=[]
for x in cells:
 name=x.splitlines()[0]
 if not name.startswith('X_'):others.append(x);continue
 r=name[2:]; old[r]=x
 assert len(pins(x))==len(pts(x))==x.count('KiCadPinType"'),r
 kind=prefix(r)
 typ=kind if kind in ['R','C','TP','L'] else (kind,val(x))
 key=typ,tuple(pins(x)),tuple((k,diff(v,pos(x))) for k,v in pts(x).items()),tuple(re.findall(r'stringDisplay "([^"]*)"',x))
 groups[key].append(r)
assert len(old)==406
new={}; mapping={}; rows=[]; seq=collections.Counter()
for refs in groups.values():
 k=prefix(refs[0]); seq[k]+=1
 name=f'V12_{k}_{seq[k]:02}' if len(refs)>1 else 'V12_'+refs[0]
 assert name not in new
 def distance(r):
  text=lambda x:[diff(tuple(map(int,t)),pos(x)) for t in re.findall(r'origin \(pt (-?\d+) (-?\d+)',x)]
  return sum(sum(abs(v) for v in diff(a,b)) for rr in refs for a,b in zip(text(old[r]),text(old[rr])))
 master=min(refs,key=distance)
 x=old[master].split('\n',1)[1]
 if len(refs)>1:
  x=x.replace('(designator "'+master+'")','(designator "'+k+'?")',1)
  if len(set(val(old[r]) for r in refs))>1:
   x=x.replace('(string "'+val(old[master])+'")','(string "'+k+'")',1)
 new[name]=name+'\n'+x
 for r in refs:
  mapping[r]=name
  rows.append([r,val(old[r]),name,master,len(refs),*diff(pos(old[r]),pos(x))])
inst=re.compile(r'(\(instance\s+X_(\w+)\s+\(viewRef NORMAL \(cellRef )(\w+)(\)\)\s+\(transform \(orientation R0\) \(origin \(pt )(-?\d+) (-?\d+)(\)\)\))')
def change(m):
 pre,r,n,mid,a,b,end=m.groups()
 assert n=='X_'+r
 dx,dy=diff(pos(old[r]),pos(new[mapping[r]]))
 return pre+mapping[r]+mid+str(int(a)+dx)+' '+str(int(b)+dy)+end
out=start+''.join('(cell\n'+x for x in list(new.values())+others)+inst.sub(change,body)
out=out.replace('R2_COMPACT_017_V11','R2_COMPACT_017_V12')
p.write_text(out,encoding='utf8')
def save(f,h,rr):
 with open(f,'w',encoding='utf-8-sig',newline='') as fp:
  w=csv.writer(fp);w.writerow(h.split());w.writerows(rr)
save('checks/PART_MAP.csv','Ref Value Cell Template Count DeltaX_mil DeltaY_mil',sorted(rows))
details=[]; targets=[]; counts=collections.Counter()
for r,x in sorted(old.items()):
 for pid,d,num,label,t in pins(x):
  dest={'open_collector':'Open Collector','passive':'Passive'}.get(t,'Keep '+d)
  counts[t]+=1
  details.append([r,mapping[r],num,label,t,d,dest])
for name,x in new.items():
 for pid,d,num,label,t in pins(x):
  if t in ['passive','open_collector']:targets.append([name,num,t])
save('checks/PIN_TYPES.csv','Ref Cell Pin Name KiCad EDIF Capture',details)
Path('Capture/types.txt').write_text(''.join(' '.join(row)+'\n' for row in targets))
print(seq,len(new),counts,len(targets))
# Re-read the serialized EDIF and reverse only the instance transformations.
v=p.read_text()
def parse(s):
 stack=[]
 for t in re.findall(r'"[^"]*"|[()]|[^\s()"]+',s):
  if t=='(':stack.append([])
  elif t==')':
   a=stack.pop()
   if stack:stack[-1].append(a)
   else:root=a
  else:stack[-1].append(t)
 assert not stack and root[0]=='edif'
 return root
def get(a,n):return [b for b in a if isinstance(b,list) and b[0]==n]
def one(a,n):
 b,=get(a,n);return b
def cells_of(s):
 lib=one(parse(s),'library')
 cc=get(lib,'cell')
 assert len(set(x[1] for x in cc))==len(cc)
 return {x[1]:x for x in cc}
def walk(a):
 for b in a:
  if isinstance(b,list):
   yield b
   yield from walk(b)
def endpoints(c,i):
 face=one(one(c,'view'),'interface')
 origin=one(one(one(i,'transform'),'origin'),'pt')
 lookup={q[1][1]:q for q in get(face,'port')}
 result={}
 for z in get(one(face,'symbol'),'portImplementation'):
  pt=one(one(one(one(z,'connectLocation'),'figure'),'dot'),'pt')
  result[z[1]]=(lookup[z[1]],tuple(int(k)+int(j) for k,j in zip(origin[1:],pt[1:])))
 assert len(result)==len(lookup)
 return result
a,b=cells_of(s),cells_of(v)
total=0;seen=set()
for k in a:
 if k.startswith('R2_'):assert a[k]==b[k]
 if not k.startswith('X_P'):continue
 for i in walk(b[k]):
  if i[0]!='instance' or i[1][2:] not in old:continue
  r=i[1][2:];seen.add(r)
  before,=[j for j in walk(a[k]) if j[:2]==i[:2]]
  link=one(one(i,'viewRef'),'cellRef')
  assert link[1]==mapping[r]
  ep=endpoints(b[link[1]],i)
  assert ep==endpoints(a['X_'+r],before),r
  total+=len(ep)
  link[1]='X_'+r
  one(i,'transform')[:]=one(before,'transform')
 assert b[k]==a[k],k
assert total==1233 and len(seen)==406
assert {(x[0],x[2]) for x in details}=={(x['Ref'],x['Pin']) for x in csv.DictReader(open('checks/PIN_NETS.csv',encoding='utf-8-sig'))}
assert len(targets)==len(set((x,y) for x,y,t in targets))
assert mapping['R1600']==mapping['R1601']
print('PASS',total,len(seen))
Path('checks/VALIDATION.json').write_text(json.dumps(dict(parts=len(seen),cells=len(new),pins=total,types=counts,cache_targets=len(targets),pin_position_changes=0,instance_property_changes=0,wire_changes=0,port_changes=0,Capture_DRC='pending'),indent=2))
import csv,collections
d=collections.defaultdict(list)
refs=collections.defaultdict(list)
for r in csv.DictReader(open('checks/PART_MAP.csv',encoding='utf-8-sig')):refs[r['Cell']].append(r['Ref'])
for line in open('Capture/types.txt'):
 c,p,t=line.split();d[c,t].append(p)
with open('checks/UPDATE_ALL.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Cell','Example','Change ONLY pins','To','Instance count','All references'])
 for (c,t),nums in sorted(d.items()):w.writerow([c,refs[c][0],' '.join(nums),t,len(refs[c]),' '.join(refs[c])])
print(len(d),len(set(c for c,t in d)))

# Final Capture export step, after V11 topology comparison.
from fix_import import fix
fix(Path('Capture/R2_COMPACT_017_V12.edf'))
