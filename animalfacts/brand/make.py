from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random
B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def grad(w,h,c1,c2):
    im=Image.new("RGB",(w,h));d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/h;d.line([(0,y),(w,y)],fill=tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3)))
    return im
def paw(d,cx,cy,s,fill):
    d.ellipse([cx-s*0.55,cy-s*0.15,cx+s*0.55,cy+s*0.75],fill=fill)
    for dx,dy,r in((-0.62,-0.35,0.22),(-0.22,-0.68,0.24),(0.22,-0.68,0.24),(0.62,-0.35,0.22)):
        d.ellipse([cx+dx*s-r*s,cy+dy*s-r*s*1.2,cx+dx*s+r*s,cy+dy*s+r*s*1.2],fill=fill)
def ctext(d,y,txt,size,fill,w,stroke=0):
    f=ImageFont.truetype(B,size);tw=d.textlength(txt,font=f)
    d.text(((w-tw)/2,y),txt,font=f,fill=fill,stroke_width=stroke,stroke_fill=(0,0,0))
# logo
L=grad(800,800,(20,110,70),(5,45,40));d=ImageDraw.Draw(L)
paw(d,400,300,190,(255,204,0))
ctext(d,520,"WILD FACT",92,(255,255,255),800,4)
ctext(d,630,"ZOO",96,(255,204,0),800,4)
L.save("/tmp/brand/profile.png")
# banner
W,H=2560,1440
Bn=grad(W,H,(16,100,64),(4,40,36));d=ImageDraw.Draw(Bn)
random.seed(3)
for _ in range(60):
    x,y=random.randint(0,W),random.randint(0,H)
    if 450<x<2110 and 480<y<960: continue
    paw(d,x,y,random.randint(30,70),(30,130,85))
paw(d,640,720,120,(255,204,0))
f=ImageFont.truetype(B,150);d.text((800,560),"WILD FACT ZOO",font=f,fill=(255,255,255),stroke_width=6,stroke_fill=(0,0,0))
f2=ImageFont.truetype(B,62);d.text((808,750),"Weird, funny & 100% true animal facts",font=f2,fill=(255,204,0))
f3=ImageFont.truetype(B,50);d.text((808,840),"New Shorts every day  •  Subscribe!",font=f3,fill=(230,240,235))
Bn.save("/tmp/brand/banner.jpg",quality=92)
