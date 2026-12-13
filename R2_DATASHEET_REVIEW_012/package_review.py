"""Create a portable review bundle without changing circuit files."""
from pathlib import Path
import hashlib,json,subprocess,zipfile,posixpath
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit
P=Path(__file__).resolve().parent
ROOT=P.parent
archive=P/'R2_REVIEW_012_FULL_PACKAGE.zip'
files={}
def add(p):
 if p.is_file():files[p.relative_to(ROOT).as_posix()]=p.read_bytes()
for p in [*P.glob('*'), *P.glob('sources/*.pdf'), *P.glob('evidence/*.txt')]:
 if p.suffix not in ('.zip','.pyc') and p.name not in ('PACKAGE_VALIDATION.json','R2_REVIEW_012_FULL_PACKAGE.zip.sha256'):add(p)
for folder in ['R2_REPAIRED_012','R2_FIX_REPORTS_012/native','R2_DATASHEET_REVIEW_008/sources']:
 names=subprocess.check_output(['git','ls-files',folder],cwd=ROOT,text=True).splitlines()
 for name in names:add(ROOT/name)
add(ROOT/'R2_DATASHEET_REVIEW_008/SOURCE_MANIFEST.json')
add(ROOT/'R2_CAPTURE_MCU_015/R2_ALL_MCU_015.edf')
for p in (ROOT/'R2_CAPTURE_MCU_015/reference/after').glob('*.svg'):add(p)
for p in (ROOT/'R2_CAPTURE_MCU_015/checks').glob('*'):add(p)
sources=json.loads((P/'SOURCE_MANIFEST.json').read_text(encoding='utf-8'))
online=[v for v in sources.values() if v['local'].startswith('https://')]
note='\n'.join('- '+v['title']+': '+v['url'] for v in online) or '없음 — 보고서에서 인용한 데이터시트 PDF 모두 포함.'
files['START_HERE_KO.txt']=('''R012 검토 보고서 패키지

1. ZIP 전체를 폴더에 압축 해제합니다. ZIP 내부에서 HTML만 바로 열지 마세요.
2. START_HERE.html 또는 R2_DATASHEET_REVIEW_012/REVIEW.html을 엽니다.
3. 보고서 목차에서 1. Application → 2. R·C 검토 순서로 읽습니다.
4. 부품표, 계산표, 미해결 항목은 같은 폴더의 CSV입니다.

포함: 보고서 HTML/Markdown, 계산 및 검토 근거, 데이터시트 PDF,
KiCad012 원본·BOM·펌웨어 정의, Capture015 EDIF·참조 SVG·검증 결과.
원래 상대경로를 유지했으므로 압축 해제 후 보고서의 로컬 링크를 사용할 수 있습니다.
제작 승인 자료가 아닙니다. 회로 변경 없음; 미해결 항목은 보고서 참조.
제조사 데이터시트의 저작권과 고지는 원저작자에게 있습니다.

인터넷 연결이 필요한 데이터시트(다운로드 실패 시 공식 링크 유지):
'''+note+'\n').encode('utf-8-sig')
files['START_HERE.html']=b'<!doctype html><html lang="ko"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=R2_DATASHEET_REVIEW_012/REVIEW.html"><a href="R2_DATASHEET_REVIEW_012/REVIEW.html">Open review report</a></html>'
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,t,a):
  for k,v in a:
   if k in ('href','src') and v:self.links.append(v)
parser=Links();parser.feed(files['R2_DATASHEET_REVIEW_012/REVIEW.html'].decode('utf-8'))
checked=[]
for url in parser.links:
 u=urlsplit(url)
 if u.scheme or not u.path:continue
 dest=posixpath.normpath(posixpath.join('R2_DATASHEET_REVIEW_012',unquote(u.path)))
 assert dest in files,('Missing local report link',url,dest)
 checked.append(dest)
manifest={name:hashlib.sha256(b).hexdigest() for name,b in sorted(files.items())}
files['PACKAGE_CONTENTS_SHA256.json']=json.dumps(manifest,indent=2,ensure_ascii=False).encode()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for name,b in sorted(files.items()):z.writestr(name,b)
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for name,h in manifest.items():assert hashlib.sha256(z.read(name)).hexdigest()==h
digest=hashlib.sha256(archive.read_bytes()).hexdigest()
(P/(archive.name+'.sha256')).write_text(digest+'  '+archive.name+'\n',encoding='ascii')
result={'archive':archive.name,'bytes':archive.stat().st_size,'sha256':digest,'files':len(files),'pdf_count':sum(n.endswith('.pdf') for n in files),'report_local_links_checked':len(checked),'online_only_sources':[v['title'] for v in online],'zip_crc':'PASS','content_hashes':'PASS'}
(P/'PACKAGE_VALIDATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
