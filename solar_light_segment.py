from solar_intro_v2 import ROOT, W, H, FPS, FF, shot, draw_sun, smooth, fade, font, txt
from PIL import Image, ImageDraw
import numpy as np
import subprocess, math, tempfile, wave
def music(path):
    rate=48000
    t=np.arange(10*rate)/rate
    mix=np.zeros((len(t),2))
    for start,freq,gain,decay in [(0,146.83,.065,4),(.04,220,.045,4.4),(.1,293.66,.033,4),(2.8,196,.052,3.5),(3.0,246.94,.034,3.2),(3.2,369.99,.018,3),(6.35,164.81,.055,3),(6.5,246.94,.033,2.6),(7.8,329.63,.035,2)]:
        u=np.maximum(t-start,0)
        amp=gain*(1-np.exp(-u*5))*np.exp(-u/decay)
        for channel,detune in enumerate([.9998,1.0002]):
            mix[:,channel]+=amp*np.sin(2*np.pi*freq*detune*u)
    mix*=np.minimum(1,(10-t)*2)[:,None]
    with wave.open(str(path),'wb') as f:
        f.setparams((2,2,rate,0,'NONE',''));f.writeframes((mix*31000).astype('<i2').tobytes())
# The window sequence uses rendered camera, moving sunlight, and depth of field from the 3D scene.
def render():
    with tempfile.TemporaryDirectory() as tmp:
        from pathlib import Path
        bed=Path(tmp)/'ambient.wav';music(bed)
        frames=ROOT/'solar-window-frames'/'w%03d.jpg'
        decode=subprocess.Popen([FF,'-loglevel','error','-framerate','3','-i',str(frames),'-vf','tpad=stop_mode=clone:stop_duration=2,minterpolate=fps=30:mi_mode=mci:me_mode=bilat:mc_mode=aobmc:vsbmc=1:search_param=12:me=epzs','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        out=ROOT/'太阳序章-第10至20秒.mp4'
        mix='[1:a]adelay=280:all=1,highpass=f=72,volume=1.15[vo];[2:a][vo]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92[a]'
        enc=subprocess.Popen([FF,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',str(ROOT/'solar-light-voice.wav'),'-i',str(bed),'-filter_complex',mix,'-map','0:v','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-b:a','224k','-ar','48000','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
        prev=shot(299/30)
        shade=Image.new('RGBA',(1,H));shade.putdata([(9,8,7,int(155*smooth((y-1240)/510))) for y in range(H)]);shade=shade.resize((W,H))
        for i in range(300):
            t=i/30
            if i>=16 and i<=268:
                raw=decode.stdout.read(864*1536*3)
                if len(raw)!=864*1536*3:raise ValueError('Incomplete window render')
                window=Image.frombytes('RGB',(864,1536),raw).resize((W,H),Image.Resampling.BICUBIC)
                # Keep the exterior softly defocused; reserve the lower third for the timed captions.
                window.paste(shade,mask=shade.getchannel('A'))
            if t<16/30:
                im=prev.copy()
            elif t<1.14:
                im=Image.blend(prev,window,fade(t,16/30,1.14))
            else: im=window.copy()
            if t>8.55:
                sol=Image.new('RGB',(W,H),(4,6,10));q=fade(t,8.55,10.25)
                draw_sun(sol,85-400*q,1320+250*q,3000+1850*q,-.12+.035*q)
                im=Image.blend(im,sol,fade(t,8.55,9.15))
            d=ImageDraw.Draw(im)
            def caption(label):
                d.text((W/2,1615),label,font=font(48,'zh'),anchor='ms',fill=(248,241,225),stroke_width=1,stroke_fill=(70,57,44))
            if 1.14<=t<3.69:caption('落在窗台上的这束光')
            if 3.69<=t<7.42:
                k=fade(t,3.69,3.96)
                ink=tuple(int(x*k) for x in (250,234,199))
                x=77;y=1520+int(15*(1-k))
                txt(d,(x,y),'08',123,ink,'serif');txt(d,(257,y),'分',44,ink,'zh')
                txt(d,(326,y),'20',123,ink,'serif');txt(d,(509,y),'秒前',44,ink,'zh')
                txt(d,(82,y+94),'这束光离开太阳',49,ink,'zh')
            if 8.10<=t<9.88:caption('它从哪儿来的？')
            enc.stdin.write(im.tobytes())
        enc.stdin.close();decode.stdout.close();decode.terminate();decode.wait()
        if enc.wait():raise RuntimeError('Encoder failed')
if __name__=='__main__':render()

