"""Solar prologue, 20–34 s. Slice geometry is computed by ray/plane intersection."""
from solar_intro_v2 import ROOT, W,H,FPS,FF,draw_sun,txt,font,fade,ivory,gold
from PIL import Image,ImageDraw,ImageFilter
import numpy as np, math, subprocess, tempfile,wave
from pathlib import Path
rng=np.random.default_rng(103)
S=800
v,u=np.mgrid[-1:1:complex(S),-1:1:complex(S)].astype('float32')
disk=u*u+v*v
z=np.sqrt(np.maximum(0,1-disk))
grain=rng.normal(0,1,(S,S)).astype('float32')
dots=rng.uniform(size=(160,4))
from solar_cutaway import sliced

def sub(d,text):
    d.text((W/2,1642),text,font=font(47,'zh'),fill=ivory,anchor='ms',stroke_width=2,stroke_fill=(47,24,14))
def plasma(t):
    cy=920;cx=540;im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im)
    # Thermal background follows the slow camera drift into the reaction.
    sw,sh=270,480
    y,x=np.mgrid[0:sh,0:sw];dist=((x-sw*.49)/130)**2+((y-sh*.49)/110)**2
    glow=np.exp(-dist);bg=np.stack([13+58*glow,9+14*glow,13+8*glow],-1)
    im=Image.fromarray(bg.astype('uint8')).resize((W,H),Image.Resampling.BILINEAR);d=ImageDraw.Draw(im)
    for a,b,c,h in dots:
        x=(a*W+18*t*c)%W;y=(b*H-24*t*(c+.25))%H
        rr=1+c*2;d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(int(51+h*58),int(29+h*30),21))
    layer=Image.new('RGB',(W,H));ld=ImageDraw.Draw(layer)
    def nucleus(x,y,rad,col):
        ld.ellipse((x-rad,y-rad,x+rad,y+rad),fill=col)
        for j in range(18,0,-1):
            f=j/18;rr=rad*f;h=(1-f)*.69
            col2=tuple(int(c+(255-c)*h) for c in col)
            ox=x-(1-f)*rad*.34;oy=y-(1-f)*rad*.34
            d.ellipse((ox-rr,oy-rr,ox+rr,oy+rr),fill=col2)
    q=fade(t,9.65,11.7)
    for i in range(4):
        ang=i*math.pi/2-.6+(1-q)*.34
        dist=315*(1-q)+23
        x=cx+math.cos(ang)*dist;y=cy+math.sin(ang)*dist*.85
        for j in range(15):
            a=ang+.004*j;l=dist+j*3.8*(1-q)
            xx=cx+math.cos(a)*l;yy=cy+math.sin(a)*l*.85
            d.point((xx,yy),fill=(211,118,58))
        cold=fade(t,11.49,11.96) if i%2 else 0
        nucleus(x,y,27,(round(245-115*cold),round(136+20*cold),round(61+105*cold)))
    from PIL import ImageChops
    im=ImageChops.add(im,layer.filter(ImageFilter.GaussianBlur(26)),scale=1.0)
    d=ImageDraw.Draw(im)
    for j in range(3):
        a=t-11.88-j*.23
        if 0<a<2.1:
            radius=int(45+a*330);intensity=1-a/2.1
            for start in [0,87,169,250]:
                d.arc((cx-radius,cy-radius,cx+radius,cy+radius),start,start+64,fill=(int(160*intensity)+35,int(95*intensity)+20,29),width=2)
    txt(d,(76,325),'核聚变',78,ivory,'title')
    txt(d,(80,399),'净过程示意',30,gold,'zh')
    if t<11.83:sub(d,'氢原子核聚变成氦')
    else:sub(d,'释放出能量')
    return im
def frame(t):
    if t>=9.65:return plasma(t)
    q0=fade(299/30,8.55,10.25)
    a=fade(t,0,3.55);zoom=fade(t,6.7,10.0)
    cx=(85-400*q0)*(1-a)+540*a
    cy=(1320+250*q0)*(1-a)+883*a
    span=math.exp(math.log(3000+1850*q0)*(1-a)+math.log(1210)*a)*(1+zoom*.64)
    im=Image.new('RGB',(W,H),(4,6,10))
    draw_sun(im,cx,cy,span,-.12+.035*q0+.018*t)
    sliced(im,cx,cy,span*.395,t)
    d=ImageDraw.Draw(im)
    if .75<t<3.4:sub(d,'太阳是离地球最近的恒星')
    if 3.95<t<8.8:
        k=fade(t,3.95,4.45)
        d.line([(cx+14,cy-5),(cx+82,cy-118),(cx+196,cy-118)],fill=(101,60,36),width=5)
        d.line([(cx+14,cy-5),(cx+82,cy-118),(cx+196,cy-118)],fill=(255,238,199),width=2)
        d.text((cx+88,cy-130),'核心',font=font(36,'zh'),anchor='ls',fill=ivory,stroke_width=2,stroke_fill=(112,58,33))
    if 5.15<t<8.85:
        k=fade(t,5.15,5.6)
        txt(d,(77,1480),'约',36,tuple(int(e*k) for e in gold),'zh')
        txt(d,(72,1597),'1500',112,tuple(int(e*k) for e in ivory),'serif')
        txt(d,(338,1594),'万摄氏度',48,tuple(int(e*k) for e in ivory),'zh')
    if t>8.83:im=Image.blend(im,plasma(t),fade(t,8.83,9.65))
    return im
def render():
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/'music.wav';sr=48000;t=np.arange(14*sr)/sr
        mix=np.zeros((len(t),2))
        for st,root in [(0,73.416),(3.55,65.41),(6.8,58.27),(9.55,73.416),(12,98.0)]:
            for j,ratio in enumerate([1,2,2.997,4.756]):
                u=np.maximum(0,t-st-.06*j);env=(1-np.exp(-3*u))*np.exp(-u/2.4)
                for ch in range(2):mix[:,ch]+=.047*env*np.sin(2*np.pi*u*root*ratio*(1+.0003*ch))
        u=np.maximum(0,t-11.9);mix+=((1-np.exp(-u*20))*np.exp(-u*2.2)*.10*np.sin(2*np.pi*587.3*u))[:,None]
        mix*=np.minimum(1,(14-t)*3)[:,None]
        with wave.open(str(path),'wb') as w:
            w.setparams((2,2,sr,0,'NONE',''));w.writeframes((mix*32000).astype('<i2').tobytes())
        cmd=[FF,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',str(ROOT/'solar-core-voice.wav'),'-i',str(path),'-filter_complex','[1:a]highpass=f=72,volume=1.15[v];[2:a][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[a]','-map','0:v','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-ar','48000','-b:a','224k','-pix_fmt','yuv420p','-movflags','+faststart',str(ROOT/'太阳序章-第20至34秒-剖面新版.mp4')]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(420):p.stdin.write(frame(i/30).tobytes())
        p.stdin.close()
        if p.wait():raise RuntimeError('Encoding failed')
if __name__=='__main__':render()



