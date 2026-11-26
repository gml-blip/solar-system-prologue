"""Composite a new arrival while preserving the approved dialogue, window and leaf."""
from pathlib import Path
import subprocess, math
from PIL import Image,ImageDraw
from solar_intro_v2 import W,H,FF,ROOT,fade,txt,gold,ivory
from solar_leaf_segment import previous,plate,move,caption
source=ROOT/'太阳序章-第46至56秒.mp4'
out=ROOT/'太阳序章-第46至56秒-地球新版.mp4'
frames=ROOT/'earth-arrival/frames'
def composite(f):
    t=f/30
    im=Image.open(frames/f'frame-{f:04}.png').convert('RGB')
    mask=Image.linear_gradient('L').resize((W,H)).point(lambda a:int(235*(a/255)**2.1));im.paste((4,6,10),(0,0,W,H),mask)
    d=ImageDraw.Draw(im);q=fade(t,.06,2.44)
    hundredths=round((2.67+(500-2.67)*q)*100)
    txt(d,(78,1404),'抵达地球 · 约' if t>=2.44 else '光离开太阳表面后',36,gold,'zh')
    txt(d,(71,1554),f'{hundredths//6000:02d}:{hundredths//100%60:02d}.{hundredths%100:02d}',110,ivory,'mono')
    if .94<t<2.76:caption(d,'飞过大约一亿五千万公里')
    if t<.65:im=Image.blend(previous,im,fade(t,0,.65))
    if t>=3.08:
        q=fade(t,2.94,5.85);window=move(plate,1+.88*q,.50+.09*q,.50-.26*q)
        im=Image.blend(im,window,fade(t,3.08,3.65))
        if t>3.5:caption(ImageDraw.Draw(im),'阳光到了地球')
    return im
def render():
    decode=subprocess.Popen([FF,'-v','error','-ss',str(110/30),'-i',str(source),'-an','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    cmd=[FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',str(source),'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(out)]
    enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for f in range(300):
        data=composite(f).tobytes() if f<110 else decode.stdout.read(W*H*3)
        if len(data)!=W*H*3:raise RuntimeError(f'Incomplete frame {f}')
        enc.stdin.write(data)
    enc.stdin.close()
    if enc.wait() or decode.wait():raise RuntimeError('Encoding failed')
if __name__=='__main__':render()

