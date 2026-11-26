from pathlib import Path
import subprocess as sp,sys,shutil,tempfile,wave,math
import numpy as np
D=Path(__file__).resolve().parent
root=D.parent
sys.path.insert(0,str(root))
from solar_light_segment import music,FF
rate=48000
exit_t=9.3
def pcm(source,start=None):
    args=[FF,'-v','error','-i',str(source)]
    if start:args+=['-t',str(start)]
    return np.frombuffer(sp.check_output(args+['-vn','-f','f32le','-ac','2','-ar',str(rate),'-']),np.float32).reshape(-1,2).copy()
def save(p,buf):
    with wave.open(str(p),'wb') as w:
        w.setparams((2,2,rate,0,'NONE',''));w.writeframes((np.clip(buf,-.99,.99)*32767).astype('<i2').tobytes())
music(D/'0-bed.wav')
for i,(name,var) in enumerate([('solar_core_segment_v2','path'),('solar_transit_segment','wav'),('solar_leaf_segment','wav'),('solar_mercury_segment','bed')],1):
    code=(root/(name+'.py')).read_text(encoding='utf-8-sig').split('def render():')[1].split('        cmd=')[0]
    exec('def extract():'+code+f'        shutil.copyfile({var},D/"{i}-bed.wav")\nextract()')
segments=[(10,[.18,3.60,7.93]),(14,[.09,3.72,8.69]),(12,[.08,4.94,7.12]),(10,[.12,5.03]),(9,[.13,3.02,6.86])]
master=np.zeros((65*rate,2),np.float32)
master[:10*rate]=pcm(root/'太阳序章-开头10秒-v2.mp4',10)[:10*rate]
off=10
for i,(length,cues) in enumerate(segments):
    bed=pcm(D/f'{i}-bed.wav')[:length*rate]
    for j,(a,b) in enumerate(zip(cues,cues[1:]+[length])):
        f=D/f'mandarin-{i}-{j}.wav';voice=pcm(f)
        active=np.flatnonzero(np.abs(voice[:,0])>.006)
        if not len(active):raise ValueError(f)
        voice=voice[max(0,active[0]-960):active[-1]+2200]
        if len(voice)/rate > (b-a-.12)*1.18:
            # Shorten unusually long breaks before speeding up spoken words.
            hop=480
            windows=voice[:len(voice)//hop*hop].reshape(-1,hop,2)
            quiet=np.max(np.abs(windows),axis=(1,2))<.018
            starts=np.flatnonzero(np.diff(np.r_[False,quiet,False].astype(int))==1)
            ends=np.flatnonzero(np.diff(np.r_[False,quiet,False].astype(int))==-1)
            for first,last in reversed(list(zip(starts,ends))):
                if last-first<=24:continue
                lo=(first+9)*hop;hi=(last-9)*hop
                blend=np.linspace(0,1,240,dtype=np.float32)[:,None]
                voice=np.concatenate((voice[:lo],voice[lo:lo+240]*(1-blend)+voice[hi-240:hi]*blend,voice[hi:]))
        speed=max(1,len(voice)/rate/(b-a-.12))
        print(f.name,'tempo',round(speed,2),flush=True)
        if speed>1:
            raw=sp.run([FF,'-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af',f'atempo={speed}','-f','f32le','-'],input=voice.tobytes(),stdout=sp.PIPE,check=True).stdout
            voice=np.frombuffer(raw,np.float32).reshape(-1,2)
        rms=np.sqrt(np.mean(voice**2));voice=voice*min(.14/max(rms,.001),.84/max(np.abs(voice).max(),.001))
        l=int(a*rate);n=min(len(voice),len(bed)-l)
        attack=max(0,l-int(.12*rate))
        release=min(len(bed),l+n+int(.23*rate))
        bed[attack:l]*=np.linspace(1,.66,l-attack,endpoint=False)[:,None]
        bed[l:l+n]=bed[l:l+n]*.66+voice[:n]
        bed[l+n:release]*=np.linspace(.66,1,release-l-n,endpoint=False)[:,None]
    master[off*rate:(off+length)*rate]=bed;off+=length
save(D/'mandarin-mix.wav',master)
sp.run([FF,'-y','-v','error','-i',str(root/'太阳系序章-65秒-地球新版.mp4'),'-i',str(D/'mandarin-mix.wav'),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',str(root/'太阳系序章-Qwen标准普通话男声版.mp4')],check=True)





