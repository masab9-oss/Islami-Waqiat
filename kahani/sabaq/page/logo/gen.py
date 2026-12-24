# original vector logo: front-view brain, two halves; the fold in the middle of the right half is a question mark
INK,BG,LIT,SHA,CR="#0B2B2E","#12706B","#FF9A5A","#F07A3A","#FFF4DC"
lob=[(-62,-150,66),(-132,-96,66),(-168,-14,62),(-150,72,62),(-82,126,62),(-50,0,110)]
def half(sx,op):
    c="".join(f'<circle cx="{sx*x-(-0)*0+sx*0}" cy="{y}" r="{r+op}"/>' for x,y,r in lob)
    x=-90 if sx>0 else 0
    return c+f'<rect x="{x}" y="-150" width="90" height="{285+0*op}"/>'
gap=6
def H(sx,body): return f'<g transform="translate({sx*gap},0)">{body}</g>'
clip="".join(f'<clipPath id="c{n}"><rect x="{x}" y="-400" width="400" height="800"/></clipPath>' for n,x in(("L",-400),("R",0)))
clipi=f'<clipPath id="iL">{half(-1,0).replace("cx=\"--","cx=\"")}</clipPath>'
L=half(1,0);Lo=half(1,15);R=half(-1,0);Ro=half(-1,15)
# folds of the left half (round strokes)
fl=['M-4,-118 C-40,-122 -62,-100 -58,-70','M-128,-160 C-104,-150 -100,-124 -112,-104','M-196,-62 C-160,-70 -132,-50 -134,-22','M-134,-22 C-134,2 -152,14 -172,12',
    'M-4,-40 C-34,-44 -60,-24 -56,4 C-52,30 -78,44 -104,36','M-190,96 C-166,78 -136,84 -126,106','M-4,62 C-36,58 -56,76 -52,102 C-49,122 -62,136 -80,138']
folds="".join(f'<path d="{d}"/>' for d in fl)
q='M44,-74 C44,-122 132,-126 134,-66 C135,-22 88,-20 88,26'
def svg(font,size,ls,y,extra=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080"><defs>
<clipPath id="cl"><rect x="-400" y="-400" width="400" height="800"/></clipPath><clipPath id="cr"><rect x="0" y="-400" width="400" height="800"/></clipPath>
<clipPath id="bl">{L}</clipPath><clipPath id="br">{R}</clipPath></defs>
<rect width="1080" height="1080" fill="{BG}"/>
<g transform="translate(540,388) scale(1.33)">
 <g fill="{INK}">{Lo}{Ro}<rect x="-41" y="100" width="82" height="136" rx="30"/></g>
 <rect x="-26" y="100" width="52" height="121" rx="18" fill="{SHA}"/><rect x="-30" y="100" width="60" height="48" fill="{INK}"/>
 <g transform="translate(-{gap},0)"><g clip-path="url(#cl)"><g fill="{SHA}">{L}</g><g clip-path="url(#bl)"><g fill="{LIT}" transform="translate(10,-20)">{L}</g>
  <g fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round">{folds}</g></g></g></g>
 <g transform="translate({gap},0)"><g clip-path="url(#cr)"><g fill="{SHA}">{R}</g><g clip-path="url(#br)"><g fill="{LIT}" transform="translate(-6,-20)">{R}</g>
  <g fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"><path d="M196,-52 C184,-34 184,-16 200,0"/><path d="M150,-158 C138,-150 136,-140 140,-128"/><path d="M190,100 C170,84 148,92 142,112"/></g>
  <path d="{q}" fill="none" stroke="{CR}" stroke-width="32" stroke-linecap="round"/><circle cx="88" cy="82" r="20" fill="{CR}"/></g></g></g>
</g>
<text x="540" y="{y}" text-anchor="middle" font-family="{font}" font-size="{size}" letter-spacing="{ls}" fill="{CR}" stroke="{INK}" stroke-width="18" stroke-linejoin="round" paint-order="stroke">Zara Socho</text>{extra}</svg>'''
FF="".join(f"@font-face{{font-family:{n};src:url({p})}}" for n,p in (("A","f_kaushan-script/package/files/kaushan-script-latin-400-normal.woff2"),("C","f_oleo-script/package/files/oleo-script-latin-700-normal.woff2"),("D","f_lilita-one/package/files/lilita-one-latin-400-normal.woff2")))
import sys
v={"A":svg("A",176,0,888),"C":svg("C",160,0,872),"D":svg("D",138,1,862)}
for k,s in v.items(): open(f"l{k}.html","w").write(f"<style>{FF}body{{margin:0}}</style>{s}")
