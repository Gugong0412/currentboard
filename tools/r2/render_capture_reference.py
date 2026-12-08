"""Render the emitted EDIF subset, not the source schematic, for visual review.

SVG previews show our interpretation of the EDIF; they are NOT Capture screenshots.
The HTML viewer uses local files and has no network dependencies.
"""
import html
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from export_capture_all import OUT, parse, children, one, identifier, readable, edif_properties, rotate


def decoded(s):
    import re
    return re.sub(r'%(\d+)%',lambda m:chr(int(m[1])),s)


def arcpoints(a,b,c):
    ax,ay=a; bx,by=b; cx,cy=c
    d=2*(ax*(by-cy)+bx*(cy-ay)+cx*(ay-by))
    if abs(d)<1e-8: return [a,b,c]
    ux=((ax*ax+ay*ay)*(by-cy)+(bx*bx+by*by)*(cy-ay)+(cx*cx+cy*cy)*(ay-by))/d
    uy=((ax*ax+ay*ay)*(cx-bx)+(bx*bx+by*by)*(ax-cx)+(cx*cx+cy*cy)*(bx-ax))/d
    r=math.hypot(ax-ux,ay-uy)
    t1=math.atan2(ay-uy,ax-ux); t2=math.atan2(by-uy,bx-ux); t3=math.atan2(cy-uy,cx-ux)
    end=(t3-t1)%(2*math.pi); mid=(t2-t1)%(2*math.pi)
    if mid>end: end-=2*math.pi
    return [(ux+r*math.cos(t1+end*i/32),uy+r*math.sin(t1+end*i/32)) for i in range(33)]


class Renderer:
    def __init__(self,path,cell=None):
        t=parse(path.read_text(encoding='ascii')); lib=one(t,'library')
        self.cells={identifier(c[1]):c for c in children(lib,'cell')}
        top=self.cells[cell or one(one(t,'design'),'cellRef')[1]]
        self.page=one(one(one(top,'view'),'contents'),'page')
        corners=children(one(one(self.page,'pageSize'),'rectangle'),'pt')
        self.width=abs(int(corners[1][1])-int(corners[0][1])); self.height=abs(int(corners[1][2])-int(corners[0][2]))
        self.fontsizes={fg[1]:int(one(fg,'textHeight')[1]) for fg in children(one(lib,'technology'),'figureGroup')}
        self.ops=[]

    def figure(self,f,transform):
        style=f[1]; color='#117247' if style=='WIRE' else '#923633'
        for g in f[2:]:
            if not isinstance(g,list): continue
            points=None
            if g[0] in ('path','polygon'):
                points=[tuple(map(float,p[1:])) for p in one(g,'pointList')[1:]]
            elif g[0]=='rectangle':
                (x1,y1),(x2,y2)=[tuple(map(float,p[1:])) for p in children(g,'pt')]
                points=[(x1,y1),(x1,y2),(x2,y2),(x2,y1),(x1,y1)]
            elif g[0]=='circle':
                (x1,y1),(x2,y2)=[tuple(map(float,p[1:])) for p in children(g,'pt')]
                cx=(x1+x2)/2; cy=(y1+y2)/2; r=math.hypot(x2-x1,y2-y1)/2
                points=[(cx+r*math.cos(i*math.tau/48),cy+r*math.sin(i*math.tau/48)) for i in range(49)]
            elif g[0]=='openShape':
                arc=one(one(g,'curve'),'arc'); points=arcpoints(*[tuple(map(float,p[1:])) for p in children(arc,'pt')])
            elif g[0]=='dot':
                self.ops.append(('dot',transform(tuple(map(float,one(g,'pt')[1:]))),color)); continue
            else: raise ValueError(g[0])
            self.ops.append(('line',[transform(p) for p in points],color,5 if style=='WIRE' else 6))

    def display(self,text,d,transform):
        xy=tuple(map(float,one(one(d,'origin'),'pt')[1:])); j=one(d,'justify')[1]
        color='#117247' if d[1]=='NETTEXT' else '#21364a'
        self.ops.append(('text',transform(xy),decoded(text),self.fontsizes[d[1]],j,color))

    def walk(self,container,transform=lambda p:(p[0],-p[1]),values=None,ref=''):
        values=values or {}
        for item in container[1:]:
            if not isinstance(item,list): continue
            typ=item[0]
            if typ=='figure': self.figure(item,transform)
            elif typ=='instance':
                cell=self.cells[one(one(item,'viewRef'),'cellRef')[1]]
                iface=one(one(cell,'view'),'interface'); sym=one(iface,'symbol')
                tr=one(item,'transform'); origin=tuple(map(int,one(one(tr,'origin'),'pt')[1:])); angles=children(tr,'orientation'); angle=int(angles[0][1][1:]) if angles else 0
                def xf(p,origin=origin,angle=angle,transform=transform):
                    x,y=rotate(p,angle); return transform((x+origin[0],y+origin[1]))
                ds=children(item,'designator'); ref2=ds[0][1] if ds else ''
                values2={**edif_properties(iface),**edif_properties(item)}
                # propertyDisplay references the EDIF identifier, not rename's display string.
                for container2 in (iface,item):
                    for prop in children(container2,'property'):
                        values2[identifier(prop[1])]=one(prop,'string')[1]
                self.walk(sym,xf,values2,ref2)
            elif typ=='net':
                if isinstance(item[1],list) and isinstance(item[1][2],list):
                    sd=item[1][2]
                    for d in children(sd,'display'): self.display(sd[1],d,transform)
                self.walk(item,transform,values,ref)
            elif typ in ('commentGraphics','portImplementation'):
                # connectLocation dots are electrical coordinates, not printed junctions.
                self.walk(item,transform,values,ref)
            elif typ=='annotate':
                sd=one(item,'stringDisplay')
                for d in children(sd,'display'): self.display(sd[1],d,transform)
            elif typ=='propertyDisplay':
                for d in children(item,'display'): self.display(values[item[1]],d,transform)
            elif typ=='keywordDisplay':
                assert item[1]=='designator'
                for d in children(item,'display'): self.display(ref,d,transform)

    def render(self,target):
        self.walk(self.page)
        svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width*.0254}mm" height="{self.height*.0254}mm" viewBox="0 0 {self.width} {self.height}">',f'<rect width="{self.width}" height="{self.height}" fill="white"/>']
        scale=3307/self.width; im=Image.new('RGB',(3307,round(self.height*scale)),'white'); draw=ImageDraw.Draw(im); fonts={}
        for op in self.ops:
            if op[0]=='line':
                _,pts,color,width=op
                svg.append(f'<polyline points="'+ ' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)+f'" fill="none" stroke="{color}" stroke-width="{width}"/>')
                draw.line([(x*scale,y*scale) for x,y in pts],fill=color,width=max(1,round(width*scale)))
            elif op[0]=='dot':
                _,(x,y),color=op; svg.append(f'<circle cx="{x}" cy="{y}" r="12" fill="{color}"/>')
                draw.ellipse(((x-12)*scale,(y-12)*scale,(x+12)*scale,(y+12)*scale),fill=color)
            else:
                _,(x,y),text,size,just,color=op
                anchor='start' if just.endswith('LEFT') else 'end' if just.endswith('RIGHT') else 'middle'
                svg.append(f'<text x="{x:.2f}" y="{y:.2f}" font-family="Arial,sans-serif" font-size="{size}" text-anchor="{anchor}" dominant-baseline="central" fill="{color}">{html.escape(text)}</text>')
                fs=max(5,round(size*scale)); fonts.setdefault(fs,ImageFont.truetype('C:/Windows/Fonts/arial.ttf',fs))
                draw.text((x*scale,y*scale),text,fill=color,font=fonts[fs],anchor={'start':'lm','middle':'mm','end':'rm'}[anchor])
        svg.append('</svg>'); target.write_text('\n'.join(svg),encoding='utf-8')
        return im


def main():
    qa=OUT/'reference/qa'; qa.mkdir(exist_ok=True)
    summary=json.loads((OUT/'checks/VALIDATION.json').read_text(encoding='utf-8'))
    contact=[]; pages=[]
    for sheet in summary['sheets']:
        n=sheet['Sheet']; im=Renderer(OUT/'edif'/f'{n}.edf').render(OUT/'reference/converted'/f'{n}.svg')
        # Page previews are rendered from EDIF, never claimed to be Capture screenshots.
        thumb=im.copy(); thumb.thumbnail((600,425)); tile=Image.new('RGB',(620,455),'#e8edf2');tile.paste(thumb,(10,25));ImageDraw.Draw(tile).text((10,5),n,fill='black');contact.append(tile)
        if n in ('B1','B2','B5_VCI','B7_VCI','B11_CORE','B12_CONNECTOR','B8_PWR'): im.save(qa/f'{n}.png')
        native='DDI_Phase2_2_R2.svg' if n=='DDI_Phase2_2_R2' else 'DDI_Phase2_2_R2-'+n+'.svg'
        assert (OUT/'reference/kicad'/native).exists()
        pages.append({'name':n,'native':'reference/kicad/'+native,'preview':'reference/converted/'+n+'.svg','parts':sheet['Parts'],'nets':sheet['Nets'],'pins':sheet['Pins'],'resistors':len(sheet['Resistors'])})
    for group in range(3):
        canvas=Image.new('RGB',(2480,1365),'white')
        for i,tile in enumerate(contact[group*12:(group+1)*12]):canvas.paste(tile,((i%4)*620,(i//4)*455))
        canvas.save(qa/f'CONTACT_{group+1}.png')
    viewer='''<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>R2 Capture 변환 비교</title>
<style>body{margin:0;font:15px Arial,sans-serif;color:#20334b;background:#edf1f5}header{padding:18px 24px;background:white;border-bottom:1px solid #ccc}h1{font-size:22px;margin:0 0 10px}p{line-height:1.6;margin:8px 0}select,button{font:inherit;padding:7px;margin-right:6px}a{color:#1357b5;margin-right:14px}nav{margin:12px 0}.panels{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:12px}section{min-width:0;background:white;border:1px solid #ccd4de}h2{font-size:16px;margin:12px}.scroll{overflow:auto;height:72vh;border-top:1px solid #ccc}.scroll img{display:block;width:100%;max-width:none}.note{color:#735200;background:#fff4ce;padding:8px 12px}.meta{font-variant-numeric:tabular-nums}@media(max-width:900px){.panels{grid-template-columns:1fr}.scroll{height:55vh}}</style>
<header><h1>R2-008 → Capture 17.2 · 전체 페이지 비교</h1>
<p>왼쪽은 KiCad가 직접 출력한 원본, 오른쪽은 EDIF 파일을 다시 읽어 그린 미리보기입니다. <strong>오른쪽은 실제 Capture 화면이 아닙니다.</strong></p>
<p class="note">35개 회로 + 최상위 구성도 · 개별 EDIF로 가져오기 · 회로 연결/값 유지 · 저항 지그재그 · 참조번호/Value 표시 정의 보완</p>
<label>페이지 <select id="sheet"></select></label><button id="prev">이전</button><button id="next">다음</button><label>확대 <select id="zoom"><option value="100">맞춤</option value="150">150%</option><option value="200">200%</option><option value="300">300%</option></select></label>
<nav><a id="edif" download>EDIF</a><a id="pins">핀 연결표</a><a id="native" target="_blank">원본 크게 보기</a><a id="preview" target="_blank">변환 미리보기 크게 보기</a><a href="README_KO.txt">사용법</a></nav><p class="meta" id="meta"></p></header>
<div class="panels"><section><h2>KiCad 원본 — 회로 변경 없음</h2><div class="scroll"><img id="left" alt="KiCad 원본 회로도"></div></section><section><h2>변환 EDIF 미리보기 — Capture 가져오기 확인 필요</h2><div class="scroll"><img id="right" alt="EDIF 변환 미리보기"></div></section></div>
<script>const pages=__PAGES__;const select=document.getElementById('sheet');for(const p of pages){const o=document.createElement('option');o.value=p.name;o.textContent=p.name;select.append(o)}function show(){const p=pages.find(x=>x.name===select.value);document.getElementById('left').src=p.native;document.getElementById('right').src=p.preview;document.getElementById('native').href=p.native;document.getElementById('preview').href=p.preview;document.getElementById('edif').href='edif/'+p.name+'.edf';document.getElementById('pins').href='checks/'+p.name+'_pins.csv';document.getElementById('meta').textContent=`소자 ${p.parts}개 · 넷 ${p.nets}개 · 핀 ${p.pins}개 · 지그재그 저항 ${p.resistors}개`;history.replaceState(null,'','#'+p.name)}select.onchange=show;document.getElementById('prev').onclick=()=>{select.selectedIndex=Math.max(0,select.selectedIndex-1);show()};document.getElementById('next').onclick=()=>{select.selectedIndex=Math.min(pages.length-1,select.selectedIndex+1);show()};document.getElementById('zoom').onchange=e=>{for(const id of ['left','right'])document.getElementById(id).style.width=e.target.value+'%'};select.value=pages.some(p=>p.name===location.hash.slice(1))?location.hash.slice(1):'B5_VCI';show();</script></html>'''
    (OUT/'COMPARE.html').write_text(viewer.replace('__PAGES__',json.dumps(pages,ensure_ascii=False)),encoding='utf-8')
    print('EDIF previews and offline comparison HTML:',len(pages))


if __name__=='__main__': main()
