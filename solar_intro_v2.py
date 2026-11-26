"""Render the 10-second prologue. Texture: NASA/SDO and AIA science team, 171 Å."""
import math
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
FF = shutil.which("ffmpeg") or "ffmpeg"
rng = np.random.default_rng(242)
def smooth(x):
    x = min(1., max(0., x))
    return x*x*(3-2*x)
def fade(t, a, b):
    return smooth((t-a)/(b-a))
@lru_cache(None)
def font(size, family):
    files = {"zh":"msyh.ttc", "title":"msyhbd.ttc", "mono":"consola.ttf", "serif":"georgia.ttf"}
    return ImageFont.truetype("C:/Windows/Fonts/"+files[family], size)
def txt(d, pos, text, size, color, family="mono"):
    d.text(pos, text, font=font(size,family), fill=color, anchor="ls")
def tint(c,k):
    return tuple(int(i*k) for i in c)
ivory=(242,232,212)
gold=(230,173,93)
# Prepare the photographic layer, removing the instrument footer and feathering its edges.
obs=Image.open(ROOT/"solar-corona-nasa.jpg").convert("RGB")
arr=np.asarray(obs,dtype=np.float32)/255
n=arr.shape[0]
yy,xx=np.mgrid[:n,:n]
edge=np.minimum.reduce([xx,n-1-xx,yy,n-1-yy])
mask=np.clip((edge-40)/100,0,1)
lum=np.clip(arr[:,:,0]*.63+arr[:,:,1]*.37,0,1)**.84
color=np.stack([1.28*lum**.83,.83*lum**1.24,.46*lum**2.3],axis=-1)
solar=Image.fromarray(np.uint8(255*np.clip(color*mask[:,:,None],0,1)))
del arr, color, yy, xx
# Mip levels preserve fine detail both on approach and in the distant establishing shot.
mips=[solar]
while mips[-1].width>64:
    size=mips[-1].width//2
    mips.append(mips[-1].resize((size,size),Image.Resampling.LANCZOS))
def draw_sun(canvas,cx,cy,span,angle):
    # Inverse-map the camera to the instrument plane. Restrict projection to its visible rectangle.
    bound=span*.62
    x0=max(0,int(cx-bound));x1=min(W,int(cx+bound)+1)
    y0=max(0,int(cy-bound));y1=min(H,int(cy+bound)+1)
    if x0>=x1 or y0>=y1:return
    src=mips[min(len(mips)-1,max(0,int(math.log2(n/span))))]
    k=src.width/span
    a=math.cos(angle)*k;b=math.sin(angle)*k
    u=src.width*.5+(x0-cx)*a+(y0-cy)*b
    v=src.height*.5-(x0-cx)*b+(y0-cy)*a
    patch=src.transform((x1-x0,y1-y0),Image.Transform.AFFINE,(a,b,u,-b,a,v),Image.Resampling.BILINEAR)
    from PIL import ImageChops
    box=(x0,y0,x1,y1)
    canvas.paste(ImageChops.add(canvas.crop(box),patch),box)
# Deterministic stars in separate depth layers, with very sparse bloom.
stars=[(rng.uniform(-200,W+200),rng.uniform(-160,H+160),rng.uniform(.2,1),rng.uniform(.2,1)) for _ in range(600)]
def background(t):
    im=Image.new("RGB",(W,H),(4,6,10));d=ImageDraw.Draw(im)
    for px,py,depth,b in stars:
        x=(px-11*t*depth)%(W+60)-30;y=(py+7*t*depth)%(H+60)-30
        c=int((28+118*b*b)*(.92+.08*math.sin(t+b*34)))
        d.ellipse((x,y,x+(.6+depth),y+(.6+depth)),fill=(c,int(c*.97),int(c*.93)))
    return im
def orbit_pos(cx,cy,rad,angle,zoom,roll):
    x=rad*math.cos(angle)*zoom;y=rad*math.sin(angle)*.44*zoom
    return cx+x*math.cos(roll)-y*math.sin(roll),cy+x*math.sin(roll)+y*math.cos(roll)
@lru_cache(None)
def planet(index):
    s=156
    y,x=np.mgrid[-1:1:complex(s),-1:1:complex(s)]
    r=x*x+y*y;z=np.sqrt(np.maximum(0,1-r))
    u=np.arctan2(x,z);v=np.arcsin(y)
    pat=np.sin(8*u+2*np.sin(9*v))+.7*np.sin(14*v+3*u)+.45*np.sin(27*u-17*v)
    base=np.array([(164,137,112),(218,173,111),(70,125,169),(179,95,63),(193,153,112),(204,184,145),(116,175,180),(85,110,170)][index],float)
    c=np.broadcast_to(base,(s,s,3)).copy()
    if index==2:
        c[pat>.45]=[119,133,101]
        c+=np.clip(np.sin(21*v+3*np.sin(u*4))+.45*np.sin(16*u+v*8)-.84,0,1)[:,:,None]*97
    else:c*= (1+.09*pat+.10*np.sin(v*26+np.sin(u*4)))[:,:,None]
    light=np.maximum(0,-.64*x-.52*y+.39*z)
    c*= (.05+.95*light**.65)[:,:,None]
    return Image.fromarray(np.uint8(np.dstack([np.clip(c,0,255),np.clip((1-r)*s,0,1)*255])))
def shot(t):
    im=background(t);d=ImageDraw.Draw(im)
    if t<3.35:
        approach=fade(t,1.7,3.7)
        zoom=1+.10*t+3.1*approach**3
        cx=385+148*fade(t,0,3.3);cy=840+48*math.sin(.75*t)
        roll=-.45+.031*t
        for j,rad in enumerate([113,173,267,351,502,630,770,938]):
            line=[orbit_pos(cx,cy,rad,a,zoom,roll) for a in np.linspace(0,2*math.pi,241)]
            d.line(line,fill=(53-j*2,52-j,51),width=2)
            angle=[-.4,2.8,.76,-1.4,2.13,-.06,-2.3,1.45][j]+t*.038/(1+j*.2)
            x,y=orbit_pos(cx,cy,rad,angle,zoom,roll)
            size=int([12,25,38,20,82,68,39,39][j]*zoom)
            p=planet(j).resize((size,size),Image.Resampling.LANCZOS)
            im.paste(p,(int(x-size/2),int(y-size/2)),p)
        draw_sun(im,cx,cy,205*zoom,-.05*t)
        k=1-fade(t,2.35,3.15)
        if k:
            txt(d,(75,198),"S O L A R   S Y S T E M",24,tint(gold,k))
            txt(d,(70,315),"太阳系",92,tint(ivory,k),"title")
            d.line((75,355,270,355),fill=tint(gold,k),width=2)
            a=fade(t,.3,1.62)
            earth=orbit_pos(cx,cy,267,.76+t*.027,zoom,roll)
            tx=earth[0]*(1-a)+cx*a;ty=earth[1]*(1-a)+cy*a
            rr=33+81*a
            for deg in range(0,360,90):
                d.arc((tx-rr,ty-rr,tx+rr,ty+rr),deg+9,deg+29,fill=tint(ivory,k),width=3)
            txt(d,(76,1537),"观测目标",29,tint(gold,k),"zh")
            txt(d,(74,1621),"地球" if t<1.03 else "太阳",66,tint(ivory,k),"title")
            txt(d,(230,1616),"EARTH" if t<1.03 else "SOL",30,tint(ivory,k))
    else:
        s=t-3.35
        # A match cut lands on the limb, followed by a tangent drift and a curved retreat.
        a=fade(s,1.15,5.55)
        span=math.exp(math.log(3850)*(1-a)+math.log(1160)*a)*(1-.009*s)
        cx=-340+128*math.sin(s*.55)+880*a
        cy=2200-70*s-910*a+185*a*a
        draw_sun(im,cx,cy,span,-.20+.021*s)
        k=fade(s,4.15,5.0)
        if k:
            y=int(1590+26*(1-k))
            d.line((77,y-121,77+int(96*k),y-121),fill=tint(gold,k),width=4)
            txt(d,(75,y-62),"太阳系   /   序章",31,tint(gold,k),"zh")
            txt(d,(68,y+94),"太阳",142,tint(ivory,k),"title")
            txt(d,(400,y+91),"Sol",89,tint(ivory,k),"serif")
    return im
def music(dest):
    rate=48000
    t=np.arange(rate*10)/rate
    track=np.zeros((len(t),2))
    def note(start,duration,f,level,pan=0,attack=.018,decay=1.0,bend=0):
        sl=(t>=start)&(t<start+duration);x=t[sl]-start
        env=(1-np.exp(-x/attack))*np.exp(-x/decay)*np.clip((duration-x)*12,0,1)
        phase=2*np.pi*(f*x+bend*.06*(1-np.exp(-x/.06)))
        sig=(np.sin(phase)+.13*np.sin(2*phase+.2)+.05*np.sin(3*phase))*env*level
        track[sl]+=sig[:,None]*[1-pan*.45,1+pan*.45]
    note(0,3.35,55,.09,attack=.5,decay=4)
    for st,f in [(1.50,784),(1.57,1046.5)]:note(st,.38,f,.11,decay=.09)
    # Filtered stereo swell resolves exactly on the cut.
    noise=rng.normal(size=len(t))
    hush=np.convolve(noise,np.ones(19)/19,mode="same")
    swell=np.clip((t-2)/1.35,0,1)**3*np.exp(-np.maximum(t-3.35,0)*5)
    track+=np.stack([hush,np.roll(hush,89)],1)*swell[:,None]*.36
    for st,root in [(3.35,73.416),(5.35,58.27),(7.35,65.406)]:
        note(st,2.55,root,.24,attack=.03,decay=1.45,bend=43)
        for i,ratio in enumerate([2,2.997,4.756,7.13]):
            note(st+.04*i,2.6,root*ratio,.061,(-1)**i*.55,attack=.23,decay=2.5)
    for j,ratio in enumerate([1,1.498,1.782,2.378,1.498,1.189,1.335,1.782,2,1.498,1.335,1.189]):
        note(3.35+j*.5,1.4,293.66*ratio,.082,pan=(-1)**j*.65,decay=.38)
    echo=int(.31*rate);track[echo:]+=.18*track[:-echo,::-1]
    track*=np.clip((10-t)*2,0,1)[:,None]
    with wave.open(str(dest),"wb") as w:
        w.setparams((2,2,rate,0,"NONE",""));w.writeframes((track/np.max(abs(track))*.82*32767).astype("<i2").tobytes())
def render():
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/"track.wav";music(wav)
        cmd=[FF,"-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(wav),"-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p","-c:a","aac","-b:a","256k","-movflags","+faststart",str(ROOT/"太阳序章-开头10秒-v2.mp4")]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(FPS*10):p.stdin.write(shot(i/FPS).tobytes())
        p.stdin.close()
        if p.wait():raise RuntimeError("Encoding failed")
if __name__=="__main__":render()


