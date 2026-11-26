"""Solar prologue, 46–56 s. Atmospheric limb, window track, then transmitted light through a leaf."""
import math, subprocess, tempfile, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from solar_intro_v2 import ROOT,W,H,FF,fade,font,txt,ivory,gold
rng=np.random.default_rng(211)
def field(w,h,grids):
    a=np.zeros((h,w),dtype='float32')
    for n,k in grids:
        noise=Image.fromarray(rng.integers(0,256,(max(3,int(n*h/w)),n),dtype='uint8'))
        a+=k*np.asarray(noise.resize((w,h),Image.Resampling.BICUBIC))/255
    return a
# Build a backlit leaf. Its midrib, secondary veins and smaller branches share one coordinate system.
lw,lh=2000,1200
y,x=np.mgrid[:lh,:lw].astype('float32')
u=x[0]/(lw-1)
midline=lh*(.52-.105*np.sin(np.pi*u)+.04*np.sin(2*np.pi*u))
width=lh*.45*np.maximum(0,np.sin(np.pi*u))**.80*(1-.17*u)
noise=field(lw,lh,[(12,.32),(47,.27),(166,.25),(620,.16)])
edge=width*(1+.013*(noise-.5)+.0017*np.sin(280*u))
alpha=np.clip((edge-np.abs(y-midline))*.83,0,1)
veins=Image.new('L',(lw,lh));vd=ImageDraw.Draw(veins)
def line(p,width,value):vd.line([tuple(a) for a in p],fill=value,width=max(1,int(width)))
for sign in [-1,1]:
    for base in np.linspace(.055,.94,23)+rng.uniform(-.01,.01,23):
        s=np.linspace(0,1,45)
        reach=min(.165,(1-base)*.79)
        ux=base+reach*(s*.64+s*s*.36);ix=np.int32(ux*(lw-1))
        vy=midline[ix]+sign*width[ix]*(s**.83)*.99
        pts=np.stack([ux*(lw-1),vy],axis=1)
        for i in range(1,len(pts)):line(pts[i-1:i+1],(1-s[i])*5+1,170)
        for si in [7,14,20,26,32,37]:
            for side in [-1,1]:
                p=pts[si];end=p+np.array([rng.uniform(19,40)*side,rng.uniform(11,30)*sign]);line([p,(p+end)*.5+[3,-2],end],2,67)
for i in range(1,lw):
    line([(i-1,midline[i-1]),(i,midline[i])],1+17*(1-i/lw),248)
network=np.asarray(veins)/255
v=np.abs(y-midline)/np.maximum(width,1)
light=(.42+.60*noise+.15*np.sin(u*3.1)-.16*np.minimum(v,1)+.045*np.sin(20*u+8*noise))
rim=np.exp(-np.maximum(edge-np.abs(y-midline),0)/3.2)
rgb=np.stack([36+94*light+network*86+rim*34,63+105*light+network*61+rim*28,21+43*light+network*19+rim*7],axis=-1)
leaf=Image.fromarray(np.uint8(np.dstack([np.clip(rgb,0,255),alpha*255])))
del x,y,noise,network,rgb
plate=Image.open(ROOT/'solar-window-frames/w024.jpg').convert('RGB')
bokeh=plate.filter(ImageFilter.GaussianBlur(30))
dust=rng.random((29,4))
def move(src,z,tx,ty):
    k=src.width/(W*z)
    return src.transform((W,H),Image.Transform.AFFINE,(k,0,tx*src.width-W*k/2,0,k,ty*src.height-H*k/2),Image.Resampling.BICUBIC)
def macro(t):
    q=fade(t,4.25,9.95)
    im=move(bokeh,1.42,.49+.08*q,.36)
    im=Image.blend(im,Image.new('RGB',im.size,(48,55,26)),.30)
    scale=.73+.39*q;ang=-.57+.065*q+.009*math.sin(t*1.4);a=math.cos(ang)/scale;b=math.sin(ang)/scale
    cx=560-130*q;cy=915-54*q+7*math.sin(t*1.2)
    L=leaf.transform((W,H),Image.Transform.AFFINE,(a,b,lw*.50-a*cx-b*cy,-b,a,lh*.50+b*cx-a*cy),Image.Resampling.BICUBIC)
    im.paste(L,mask=L.getchannel('A'))
    d=ImageDraw.Draw(im)
    for vx,vy,dep,off in dust:
        px=(vx*W+t*(4+dep*9))%W;py=(vy*H-t*dep*10)%H
        if px<380 and py<1100:d.ellipse((px,py,px+2,py+2),fill=(182,171,122))
    return im
# Render a curved atmospheric horizon with multi-scale cloud texture.
ew,eh=1300,1600
ey,ex=np.mgrid[:eh,:ew].astype('float32')
cloud=field(ew,eh,[(8,.32),(25,.23),(65,.18),(147,.15),(425,.12)])
alt=ey-(540+.00039*(ex-360)**2-.21*(ex-360))
sky=np.exp(-np.maximum(-alt,0)/34);ocean=np.exp(-np.maximum(alt,0)/560)
wisp=np.clip((cloud-.46)*3.7,0,1)*np.clip(alt/48,0,1)
rgb=np.stack([4+sky*39*ocean,7+sky*98*ocean,15+sky*151*ocean],-1)+wisp[:,:,None]*np.array([161,136,98])
rim=np.exp(-abs(alt)/5.8);rgb+=rim[:,:,None]*[179,128,66]
earth=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
def caption(d,s):d.text((540,1640),s,font=font(44,'zh'),anchor='ms',fill=ivory,stroke_width=2,stroke_fill=(53,50,38))
def startframe():
    cmd=[FF,'-v','error','-ss','11.96','-i',str(ROOT/'太阳序章-第34至46秒.mp4'),'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-']
    return Image.frombytes('RGB',(W,H),subprocess.check_output(cmd))
previous=startframe()
def frame(t):
    if t==0:return previous
    if t<3.65:
        z=1.71+.24*t
        im=move(earth,z,.48+.043*t,.44+.035*t)
        veil=Image.linear_gradient('L').resize((W,H)).point(lambda a:int(180*(a/255)**1.5));im.paste((5,10,16),(0,0,W,H),veil);d=ImageDraw.Draw(im)
        sec=2.67+(500-2.67)*fade(t,0,2.85);v=round(sec*100)
        txt(d,(78,1404),'光离开太阳表面后' if t<2.85 else '抵达地球 · 约',36,gold,'zh')
        txt(d,(71,1554),f'{v//6000:02d}:{v//100%60:02d}.{v%100:02d}',110,ivory,'mono')
        if t<.90:im=Image.blend(previous,im,fade(t,0,.90))
    if 2.94<t<5.85:
        q=fade(t,2.94,5.85)
        window=move(plate,1+.88*q,.50+.09*q,.50-.26*q)
        if t<3.65:im=Image.blend(im,window,fade(t,2.94,3.65))
        else:im=window
    if t>4.65:
        m=macro(t)
        if t<5.85:im=Image.blend(im,m,fade(t,4.65,5.85))
        else:im=m
    d=ImageDraw.Draw(im)
    if .94<t<2.76:caption(d,'飞过大约一亿五千万公里')
    elif 3.5<t<4.6:caption(d,'阳光到了地球')
    elif 5.08<t<6.8:caption(d,'这片叶子借着光')
    elif 6.96<t<9.72:caption(d,'把水和二氧化碳变成糖')
    return im
def render():
    with tempfile.TemporaryDirectory() as temp:
        wav=Path(temp)/'score.wav';sr=48000;t=np.arange(10*sr)/sr;mix=np.zeros((len(t),2))
        for st,freq in [(0,110),(2.85,146.83),(5.0,196),(7.35,130.81)]:
            for j,ratio in enumerate([1,1.5,2,2.52]):
                u=np.maximum(0,t-st-.045*j);env=(1-np.exp(-u*4))*np.exp(-u/2.2)
                for ch in [0,1]:mix[:,ch]+=.033*env*np.sin(2*np.pi*u*freq*ratio*(1+ch*.00034))
        mix*=np.minimum(1,(10-t)*3)[:,None]
        with wave.open(str(wav),'wb') as w:
            w.setparams((2,2,sr,0,'NONE',''));w.writeframes((mix*32000).astype('<i2').tobytes())
        cmd=[FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(ROOT/'solar-leaf-voice.wav'),'-i',str(wav),'-filter_complex','[1:a]highpass=f=72,volume=1.15[v];[2:a][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[a]','-map','0:v','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-ar','48000','-b:a','224k','-pix_fmt','yuv420p','-movflags','+faststart',str(ROOT/'太阳序章-第46至56秒.mp4')]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i in range(300):p.stdin.write(frame(i/30).tobytes())
        p.stdin.close()
        if p.wait():raise RuntimeError('Encoding failed')
if __name__=='__main__':render()


