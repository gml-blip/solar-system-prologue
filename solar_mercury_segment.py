"""The solar prologue's closing shot: 56–65 seconds."""
import math, subprocess, wave, tempfile
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw
import numpy as np
from solar_intro_v2 import ROOT,W,H,FF,background,draw_sun,planet,txt,font,ivory,gold,fade

@lru_cache(None)
def mercury():
    # Stamp impact bowls, raised rims and ejecta into a height field, then light the curved surface.
    n=1420
    rng=np.random.default_rng(8701)
    def noise(q):
        a=rng.integers(0,256,(q,q),dtype='uint8')
        return np.asarray(Image.fromarray(a).resize((n,n),Image.Resampling.BICUBIC),dtype='float32')/255
    broad=noise(19); fine=noise(405); med=noise(98)
    elev=3*broad+1.3*med+.5*fine
    albedo=.33+.25*broad+.14*med+.12*fine
    for rad,num in [(65,19),(32,72),(15,330),(6,1700),(2.8,2900)]:
        for _ in range(num):
            r=rad*rng.uniform(.6,1.4);cx,cy=rng.uniform(0,n,2)
            x0=max(0,int(cx-r*1.55));x1=min(n,math.ceil(cx+r*1.55))
            y0=max(0,int(cy-r*1.55));y1=min(n,math.ceil(cy+r*1.55))
            y,x=np.mgrid[y0:y1,x0:x1]
            angle=np.arctan2(y-cy,x-cx)
            d=np.hypot(x-cx,y-cy)/r*(1+.028*np.sin(5*angle+cx)+.017*np.sin(9*angle+cy))
            crater=-.26*np.maximum(0,1-d*d)+.16*np.exp(-((d-.94)/.13)**2)
            if rad>=32:crater+=.095*np.exp(-(d/.16)**2)
            elev[y0:y1,x0:x1]+=r*crater
            albedo[y0:y1,x0:x1]+=.065*np.exp(-((d-1.03)/.25)**2)-.029*np.exp(-(d/.8)**2)
    gy,gx=np.gradient(elev)
    y,x=np.mgrid[-1:1:complex(n),-1:1:complex(n)].astype('float32')
    r2=x*x+y*y;z=np.sqrt(np.maximum(0,1-r2))
    a=np.arctan2(x,z);b=np.arcsin(y)
    ix=np.clip(((a/np.pi+.5)*(n-1)).astype(int),0,n-1);iy=np.clip(((b/np.pi+.5)*(n-1)).astype(int),0,n-1)
    dx=gx[iy,ix];dy=gy[iy,ix]
    nx=x-dx*np.cos(a)+dy*np.sin(b)*np.sin(a)
    ny=y-dy*np.cos(b);nz=z+dx*np.sin(a)+dy*np.sin(b)*np.cos(a)
    diffuse=np.maximum(0,(-.83*nx-.38*ny+.40*nz)/np.sqrt(nx*nx+ny*ny+nz*nz))
    v=albedo[iy,ix]*(.032+1.35*diffuse**.79)
    rgb=np.clip(v[:,:,None]*[251,232,206],0,255)
    return Image.fromarray(np.uint8(np.dstack([rgb,255*np.clip((1-r2)*n/2,0,1)])))
def previous():
    cmd=[FF,'-v','error','-ss','9.966','-i',str(ROOT/'太阳序章-第46至56秒.mp4'),'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-']
    return Image.frombytes('RGB',(W,H),subprocess.check_output(cmd))
leaf=previous()
def frame(t):
    im=background(t+1.4);d=ImageDraw.Draw(im)
    approach=fade(t,5.25,7.9)
    # The camera moves from Earth's orbit toward the inner orbit. Curves share a common Sun.
    angle=-.43-.055*fade(t,1,5)
    c,s=math.cos(angle),math.sin(angle)
    def proj(r,p):
        x=r*math.cos(p);y=r*math.sin(p)*.54
        return np.array([c*x-s*y,s*x+c*y])
    positions=[proj(rad,theta+t*rate) for rad,theta,rate in [(225,-.13,.062),(405,2.0,.045),(595,.59,.026),(810,2.8,.019)]]
    q=fade(t,.85,4.65)
    focus=positions[2]*(1-q)+positions[0]*q
    zoom=.99+.32*q+approach**2*10.7
    origin=np.array([552,865])-focus*zoom
    def screen(v):return origin+zoom*v
    for j,rad in enumerate([225,405,595,810]):
        pts=[tuple(screen(proj(rad,b))) for b in np.linspace(0,math.tau,241)]
        d.line(pts,fill=(92,72,51) if j in [0,2] else (51,47,45),width=2)
    draw_sun(im,*origin,172*zoom,angle*.11)
    for j,p in enumerate(positions):
        x,y=screen(p);size=max(10,int([24,33,45,21][j]*zoom))
        if x+size<0 or x-size>W or y+size<0 or y-size>H:continue
        obj=(mercury() if j==0 else planet(j)).resize((size,size),Image.Resampling.LANCZOS)
        im.paste(obj,(int(x-size/2),int(y-size/2)),obj)
    if 1<t<5.85:
        point=screen(focus);radius=49+14*math.sin(math.pi*q)
        for degree in range(0,360,90):d.arc((point[0]-radius,point[1]-radius,point[0]+radius,point[1]+radius),degree+9,degree+41,fill=gold,width=2)
    if .85<t<2.75:
        txt(d,(74,1410),'太阳 → 地球',36,gold,'zh')
        txt(d,(74,1532),'约 8 分 20 秒',66,ivory,'zh')
    if 3.05<t<6.48:
        txt(d,(74,1410),'太阳 → 水星',36,gold,'zh')
        txt(d,(74,1532),'平均约 3 分 13 秒',64,ivory,'zh')
    if t<1.21:im=Image.blend(leaf,im,fade(t,.04,1.21))
    if t>6.13:
        k=fade(t,6.13,6.42);hero=background(2+t*.3)
        size=int(112+750*fade(t,6.13,8.55));body=mercury().resize((size,size),Image.Resampling.LANCZOS)
        hero.paste(body,(int(555-size/2),int(880-size/2)),body)
        d=ImageDraw.Draw(hero)
        if t>6.8:
            h=fade(t,6.8,7.73); col=lambda c:tuple(int(a*h) for a in c)
            d.line((77,1440,77+int(98*h),1440),fill=col(gold),width=4)
            txt(d,(75,1505),'下一站',34,col(gold),'zh')
            txt(d,(70,1674),'水星',134,col(ivory),'title')
            txt(d,(387,1666),'Mercury',80,col(ivory),'serif')
        im=Image.blend(im,hero,k)
    return im
def render():
    with tempfile.TemporaryDirectory() as temp:
        bed=Path(temp)/'score.wav';sr=48000;t=np.arange(9*sr)/sr;mix=np.zeros((len(t),2))
        for st,root in [(0,130.81),(2.6,98),(4.7,110),(6.55,146.83)]:
            for j,ratio in enumerate([1,1.5,2,2.52]):
                u=np.maximum(0,t-st-.045*j);env=(1-np.exp(-u*4))*np.exp(-u/2.2)
                for ch in [0,1]:mix[:,ch]+=.033*env*np.sin(2*np.pi*u*root*ratio*(1+ch*.00034))
        for st,hz in [(5.65,784),(5.72,1046.5)]:
            u=np.maximum(0,t-st);mix+=((1-np.exp(-u*65))*np.exp(-u/.09)*.12*np.sin(2*np.pi*hz*u))[:,None]
        mix*=np.minimum(1,(9-t)*1.4)[:,None]
        with wave.open(str(bed),'wb') as f:
            f.setparams((2,2,sr,0,'NONE',''));f.writeframes((mix*31000).astype('<i2').tobytes())
        cmd=[FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(bed),'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-ar','48000','-b:a','224k','-pix_fmt','yuv420p','-movflags','+faststart',str(ROOT/'太阳序章-第56至65秒.mp4')]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(270):p.stdin.write(frame(i/30).tobytes())
        p.stdin.close()
        if p.wait():raise RuntimeError('Encoding failed')
if __name__=='__main__':render()

