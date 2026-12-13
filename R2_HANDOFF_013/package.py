from pathlib import Path as P
from hashlib import sha256
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json,zipfile,posixpath
k,c,r,v,d,h=map(P,['R2_REPAIRED_013','R2_CAPTURE_MCU_016','R2_DATASHEET_REVIEW_013','R2_FIX_REPORTS_013','R2_DATASHEET_REVIEW_008','R2_HANDOFF_013'])
z=h/'R2_KiCad013_Capture016_Review013.zip'
for f,m in json.loads((v/'native_with_guide/input_manifest.json').read_text()).items():
    assert sha256((k/f).read_bytes()).hexdigest()==m['sha256'],f
files=[c/'R2_ALL_MCU_016.edf',c/'README_KO.txt',v/'FB_CHANGES.json',v/'CHECKS_R013.json',v/'native_configured/verification_summary.json',d/'SOURCE_MANIFEST.json']
for folder in [k,c/'reference/after',c/'checks',r,v/'native_with_guide',d/'sources']:
    files.extend(p for p in folder.rglob('*') if p.is_file() and p.suffix not in ['.kicad_prl','.py','.pyc','.cjs','.png'] and not p.name.startswith(('~','.')))
data={p.as_posix():p.read_bytes() for p in sorted(files)}
def links(folder):
    return ''.join(f'<a href="{p.as_posix()}">{p.stem.replace("DDI_Phase2_2_R2-","")}</a>' for p in sorted(folder.glob('*.svg')))
data['START_HERE.html']=f"""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DDI R2 · 설계 검토</title>
<style>body{{background:#eff4f7;color:#132e45;font:16px/1.7 'Malgun Gothic',sans-serif;max-width:950px;margin:5vh auto;padding:0 4%}}section{{background:white;padding:16px 24px;margin:16px 0;border-radius:12px;border-left:5px solid #14786e}}h2{{margin:0;font-size:21px}}a{{color:#06567c;background:#eaf4fa;text-decoration:none;display:inline-block;padding:5px 10px;border-radius:6px;margin:4px;overflow-wrap:anywhere;max-width:90%}}a:hover{{text-decoration:underline}}summary{{cursor:pointer;margin:10px 0}}strong{{color:#994309}}</style>
<small>DDI CURRENT BOARD　/　R2　·　12 CHANNELS</small><h1>전류측정보드 설계 검토</h1>
<strong>제작 승인 보류</strong>　MOSCATO 내부 회로 작성과 실물 검증이 남아 있습니다. 전체 압축을 해제하고 폴더 구조를 유지하세요.
<section><h2>01　KiCad 10 · R013</h2><p>R2_REPAIRED_013 폴더에서 DDI_Phase2_2_R2.kicad_pro를 여세요. 38번 시트는 무축척 배치 가이드입니다.</p>
<a href="{k}/svg/DDI_Phase2_2_R2.svg">전체 구조</a><a href="{k}/svg/DDI_Phase2_2_R2-PCB_GUIDE.svg">38번 배치도</a><a href="{k}/PCB_DRAWING_GUIDE_KO.html">PCB 배선 지침</a><a href="{k}/BOM.csv">BOM</a><a href="{v}/native_with_guide/verification_summary.json">최종 검증 결과</a>
<details><summary>시트별 회로도 38장</summary>{links(k/'svg')}</details></section>
<section><h2>02　Capture CIS 17.2 · 016</h2><p>R2_CAPTURE_MCU_016 폴더의 R2_ALL_MCU_016.edf 하나를 가져오세요. 회사 PC에서 가져온 뒤 핀과 배선을 확인하세요.</p>
<a href="{c}/README_KO.txt">가져오기 안내</a><a href="{c}/checks/PHYSICAL_PIN_NETS.csv">핀별 넷 대조표</a>
<details open><summary>변환 결과 비교용 도면 14장</summary>{links(c/'reference/after')}</details></section>
<section><h2>03　설계 검토 보고서 · R013</h2><p>B01–B15의 데이터시트 근거와 계산식을 확인하세요. 008 폴더는 공통 참고자료 보관용입니다.</p>
<a href="{r}/REVIEW.html">보고서 열기</a><a href="{r}/OPEN_ITEMS.csv">미결 항목</a><a href="{r}/BLOCK_CALCULATIONS.csv">블록별 계산</a><a href="{r}/DIVIDER_CALCULATIONS.csv">분압 계산</a></section></html>""".encode()
class Check(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for key,url in attrs:
            if key not in ('href','src') or not url: continue
            u=urlsplit(url)
            if u.scheme or not u.path: continue
            dest=posixpath.normpath(posixpath.join(posixpath.dirname(name),unquote(u.path)))
            assert dest in data,(name,dest)
for name,b in data.items():
    if name.endswith('.html'): Check().feed(b.decode('utf8'))
for ext,n in [('.kicad_sch',38),('.edf',1),('.svg',52),('.pdf',14)]:
    assert sum(f.endswith(ext) for f in data)==n,ext
data['SHA256SUMS.txt']=''.join(f'{sha256(b).hexdigest()}  {f}\n' for f,b in data.items()).encode()
with zipfile.ZipFile(z,'w') as out:
    for f,b in data.items(): out.writestr(zipfile.ZipInfo(f),b,zipfile.ZIP_DEFLATED,7)
with zipfile.ZipFile(z) as out:
    assert out.testzip() is None and all(out.read(f)==b for f,b in data.items())
digest=sha256(z.read_bytes()).hexdigest()
z.with_suffix('.zip.sha256').write_text(f'{digest}  {z.name}\n')
print(len(data),z.stat().st_size,digest)
