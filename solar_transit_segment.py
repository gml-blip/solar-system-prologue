"""12-second sequence. Track an energy marker through the cutaway, then start the flight clock."""
from pathlib import Path
import math, subprocess, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from solar_intro_v2 import ROOT, FF, W, H, solar, fade, font, txt, ivory, gold
from solar_cutaway import sliced
from solar_core_segment_v2 import plasma

N=2304
R=870
mid=N/2
exit_t=9.3
full=Image.new("RGB",(N,N),(4,6,10))
side=round(R/.395)
observation=solar.resize((side,side),Image.Resampling.LANCZOS)
from PIL import ImageChops
ob_layer=Image.new('RGB',(N,N));ob_layer.paste(observation,(int(mid-side/2),int(mid-side/2)));full=ImageChops.add(full,ob_layer)
interior=full.copy()
sliced(interior,mid,mid,R,6.1)
start=plasma(419/30)
rng=np.random.default_rng(44)
# The marker depicts net outward transport. Its jagged and looping segments mark different regimes.
u=np.linspace(0,1,151)
base=np.column_stack((.84*u,-.5426*u))
jitter=rng.normal(0,.032,(len(u),2))
envelope=np.sin(np.pi*np.minimum(u/.72,1))**.7
path=base+jitter*envelope[:,None]
outer=np.maximum(0,(u-.7)/.3)
path[:,0]+=.035*np.sin(outer*math.pi*4)*np.sin(outer*math.pi)
path[:,1]+=.055*np.sin(outer*math.pi*4+.6)*np.sin(outer*math.pi)
path=mid+path*R
def frame(t):
    fraction=min(t/exit_t,1)
    h=fraction*(len(path)-1);i=min(int(h),len(path)-2)
    point=path[i]+(h-i)*(path[i+1]-path[i])
    direction=np.array([.84,-.5426])
    if t>exit_t: point=path[-1]+direction*(t-exit_t)*255
    # Ease off the initial macro view, then track the surface crossing along its tangent.
    scale=1.60-.77*fade(t,0,3.1)+.49*fade(t,4.1,8.4)-.47*fade(t,exit_t,12.6)
    anchor=np.array([530+70*fade(t,0,3)+40*fade(t,exit_t,12),940-100*fade(t,3,8)])
    center=mid+direction*(fraction*R*.95+max(0,t-exit_t)*255*.80)
    left,top=center-anchor/scale
    def screen(points):return (points-[left,top])*scale
    def warp(tex):
        return tex.transform((W,H),Image.Transform.AFFINE,(1/scale,0,left,0,1/scale,top),Image.Resampling.BILINEAR,fillcolor=(4,6,10))
    surface=fade(t,6.9,8.4)
    im=warp(full if surface==1 else interior)
    if 0<surface<1:im=Image.blend(im,warp(full),surface)
    pos=screen(point)
    trail=screen(np.vstack((path[max(0,i-22):i+1],point)))
    if t>exit_t:trail=screen(np.vstack((path[-1]+direction*max(0,255*(t-exit_t)-315),point)))
    layer=Image.new("RGB",(W,H));ld=ImageDraw.Draw(layer)
    if len(trail)>1:
        for j in range(1,len(trail)):
            f=j/(len(trail)-1);ld.line([tuple(trail[j-1]),tuple(trail[j])],fill=(int(248*f),int(218*f),int(145*f)),width=3)
    x,y=pos
    ld.ellipse((x-7,y-7,x+7,y+7),fill=(255,246,201))
    from PIL import ImageChops
    im=ImageChops.add(im,layer.filter(ImageFilter.GaussianBlur(8)));im=ImageChops.add(im,layer)
    d=ImageDraw.Draw(im)
    if t<.82:im=Image.blend(start,im,fade(t,.05,.82));d=ImageDraw.Draw(im)
    if 1.1<t<4.8:
        s='能量从核心传到表面' if t<2.6 else '要经历漫长的旅程'
        d.text((540,1648),s,font=font(46,'zh'),anchor='ms',fill=ivory,stroke_width=2,stroke_fill=(64,33,19))
    if 5.0<t<7.32:
        d.text((540,1648),'前面说的八分多钟',font=font(46,'zh'),anchor='ms',fill=ivory,stroke_width=2,stroke_fill=(64,33,19))
    if 7.32<=t<exit_t:
        d.text((540,1648),'从光离开太阳表面的这一刻',font=font(46,'zh'),anchor='ms',fill=ivory,stroke_width=2,stroke_fill=(64,33,19))
    if t>=exit_t:
        veil=Image.linear_gradient('L').resize((W,H)).point(lambda a:int(125*(a/255)**2*fade(t,exit_t,exit_t+.25)));im.paste((8,7,10),(0,0,W,H),veil);d=ImageDraw.Draw(im)
        elapsed=round((t-exit_t)*100)
        txt(d,(78,1404),'光离开太阳表面后',36,gold,'zh')
        txt(d,(71,1554),f'00:{elapsed//100:02d}.{elapsed%100:02d}',110,ivory,'mono')
    return im
def render():
    with tempfile.TemporaryDirectory() as folder:
        wav=Path(folder)/'bed.wav';rate=48000;t=np.arange(12*rate)/rate
        mix=np.zeros((len(t),2))
        for st,root in [(0,98),(2.65,73.42),(5.2,82.41),(7.8,73.42),(exit_t,110)]:
            for j,ratio in enumerate([1,2,2.997,4.756]):
                u=np.maximum(0,t-st-.04*j);env=(1-np.exp(-u*4))*np.exp(-u/2)
                for ch in [0,1]:mix[:,ch]+=.038*env*np.sin(2*np.pi*root*ratio*u*(1+.00028*ch))
        u=np.maximum(0,t-exit_t);mix+=((1-np.exp(-u*100))*np.exp(-u*3.6)*.10*np.sin(2*np.pi*880*u))[:,None]
        mix*=np.minimum(1,(12-t)*4)[:,None]
        with wave.open(str(wav),'wb') as w:
            w.setparams((2,2,rate,0,'NONE',''));w.writeframes((mix*31000).astype('<i2').tobytes())
        cmd=[FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(ROOT/'solar-transit-voice.wav'),'-i',str(wav),'-filter_complex','[1:a]atempo=1.055,highpass=f=72,volume=1.15[v];[2:a][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[a]','-map','0:v','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-ar','48000','-b:a','224k','-pix_fmt','yuv420p','-movflags','+faststart',str(ROOT/'太阳序章-第34至46秒.mp4')]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(360):p.stdin.write(frame(i/30).tobytes())
        p.stdin.close()
        if p.wait():raise RuntimeError('Encoding failed')
if __name__=='__main__':render()

