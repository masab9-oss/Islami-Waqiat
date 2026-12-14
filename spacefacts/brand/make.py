from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
B="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def bg(w,h):
    im=Image.new("RGB",(w,h));d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/h;d.line([(0,y),(w,y)],fill=(int(25*(1-t)+5*t),int(10*(1-t)+5*t),int(70*(1-t)+25*t)))
    random.seed(7)
    for _ in range(w*h//2500):
        x,y=random.randint(0,w),random.randint(0,h);r=random.choice([1,1,1,2,3]);c=random.randint(170,255)
        d.ellipse([x-r,y-r,x+r,y+r],fill=(c,c,255))
    return im
def planet(im,cx,cy,r):
    glow=Image.new("RGBA",im.size,(0,0,0,0));g=ImageDraw.Draw(glow)
    g.ellipse([cx-r*1.25,cy-r*1.25,cx+r*1.25,cy+r*1.25],fill=(120,80,255,90));glow=glow.filter(ImageFilter.GaussianBlur(r*0.2))
    im.paste(glow,(0,0),glow);d=ImageDraw.Draw(im)
    for i in range(r,0,-1):
        t=i/r;d.ellipse([cx-i,cy-i,cx+i,cy+i],fill=(int(255*(1-t)+230*t),int(190*(1-t)+120*t),int(80*(1-t)+40*t)))
    d.ellipse([cx-r*1.9,cy-r*0.45,cx+r*1.9,cy+r*0.45],outline=(255,220,140),width=max(4,r//12))
    d.pieslice([cx-r,cy-r,cx+r,cy+r],180,360,fill=None)
def ctext(d,w,y,txt,size,fill):
    f=ImageFont.truetype(B,size);tw=d.textlength(txt,font=f);d.text(((w-tw)/2,y),txt,font=f,fill=fill,stroke_width=4,stroke_fill=(0,0,0))
L=bg(800,800);planet(L,400,300,150);d=ImageDraw.Draw(L)
ctext(d,800,520,"COSMIC FACT",86,(255,255,255));ctext(d,800,625,"ZONE",96,(255,200,80));L.save("profile.png")
W,H=2560,1440;Bn=bg(W,H);planet(Bn,700,720,120);d=ImageDraw.Draw(Bn)
d.text((900,580),"COSMIC FACT ZONE",font=ImageFont.truetype(B,140),fill=(255,255,255),stroke_width=6,stroke_fill=(0,0,0))
d.text((908,760),"Mind-blowing space facts in under a minute",font=ImageFont.truetype(B,58),fill=(255,200,80))
d.text((908,845),"New Shorts every day  •  Subscribe!",font=ImageFont.truetype(B,48),fill=(220,220,255))
Bn.save("banner.jpg",quality=92)
