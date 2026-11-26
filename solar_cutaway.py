"""Procedural plasma textures, then an orthographic three-plane cut through the solar globe."""
import math
from functools import lru_cache
import numpy as np
from PIL import Image
from solar_intro_v2 import fade

@lru_cache(None)
def materials():
    n=1536
    y,x=np.mgrid[:n,:n].astype('float32')
    random=np.random.default_rng(887)
    def noise(size):
        src=Image.fromarray(random.integers(0,256,(size,size),dtype=np.uint8))
        return np.asarray(src.resize((n,n),Image.Resampling.BICUBIC)).astype('float32')/255
    broad=noise(12);mid=noise(43);fine=noise(144)
    dx=(broad-.5)*112+(mid-.5)*37+(fine-.5)*8;dy=(noise(16)-.5)*94+(fine-.5)*19
    X=x+dx;Y=y+dy
    # Warped cellular boundaries trace the overturning plasma; use multiple scales of turbulence.
    scale=38
    ix=np.floor(X/scale).astype(int);iy=np.floor(Y/scale).astype(int)
    sites=random.random((64,64,2)).astype('float32')*.82+.09
    d1=np.full(x.shape,9,dtype='float32');d2=d1.copy()
    for j in (-1,0,1):
        for i in (-1,0,1):
            offset=sites[(iy+j)%64,(ix+i)%64]
            dist=(X/scale-ix-i-offset[:,:,0])**2+(Y/scale-iy-j-offset[:,:,1])**2
            d2=np.minimum(d2,np.maximum(d1,dist));d1=np.minimum(d1,dist)
    edge=np.exp(-5.6*(np.sqrt(d2)-np.sqrt(d1)))
    cloud=.45*broad+.30*mid+.16*fine+.09*noise(540)
    filament=np.exp(-3.4*abs(np.sin(.026*X+.033*Y+5*broad+2*mid+.55*fine)))
    return tuple(np.uint8(np.clip(a,0,1)*255) for a in (cloud,edge,filament))
def sliced(im,cx,cy,r,t):
    k=fade(t,3,5.15)
    if not k:return
    # Work at screen pixel resolution, including during the camera move.
    x0=max(0,int(cx-r));y0=max(0,int(cy-r))
    x1=min(im.width,math.ceil(cx+r));y1=min(im.height,math.ceil(cy+r))
    yy,xx=np.mgrid[y0:y1,x0:x1].astype('float32')
    u=(xx-cx)/r;v=(yy-cy)/r; roll=-.30+.065*math.sin(t*.61)
    x=u*math.cos(roll)+v*math.sin(roll);y=v*math.cos(roll)-u*math.sin(roll)
    disk=x*x+y*y
    left=x/math.tan(-.31*k)
    right=x/math.tan((1.30+.09*math.sin(t*.66))*k)
    floor=(y-.1*x)/.52
    z=np.maximum(np.maximum(left,right),floor)
    mask=(disk<1)&(z<np.sqrt(np.maximum(0,1-disk)))
    rr=np.sqrt(x*x+y*y+z*z)
    core=np.sqrt(np.maximum(0,.218**2-disk))
    ball=(disk<.218**2)&(core>z)
    # Coordinates are attached to each face, so textures stay registered while the camera moves.
    a=np.where(z==floor,x,np.sign(x)*np.hypot(x,z));b=np.where(z==floor,np.hypot(y,z)*np.sign(y),y)
    uvx=((a*.42+.48)*1535).astype(int)%1536;uvy=((b*.42+.50)*1535).astype(int)%1536
    cloud,edge,fil=(m[uvy,uvx]/255 for m in materials())
    radial=np.minimum(rr,1)
    hot=np.exp(-radial*radial*4)
    cells=np.clip((radial-.69)*55,0,1)
    near_core=np.exp(-((radial-.22)/.08)**2)
    # Amber diffusion around the core gives way to darker, copper-red convection cells.
    inner=cloud*58+fil*22
    outer=cloud*81+edge*(22+35*cloud)+fil*32
    shade=np.where(z==floor,.78,np.where(z==left,.66,1))
    rim=np.exp(-((radial-.705)/.005)**2)*24+np.exp(-((radial-.983)/.006)**2)*36
    rgb=[]
    for inside,outside,hotlift,ir in [(181,111,62,1),(65,29,108,.76),(15,10,48,.29)]:
        val=(inside+inner*ir)*(1-cells)+(outside+outer*ir)*cells
        rgb.append((val+hot*hotlift+rim*ir+near_core*14)*shade)
    color=np.stack(rgb,-1)
    lum=np.sqrt(np.maximum(0,1-disk/.218**2))
    for c,(base,lift) in enumerate([(251,4),(158,94),(58,137)]):
        color[:,:,c]=np.where(ball,base+lift*lum+(cloud-.5)*22,color[:,:,c])
    # Screen-space mask supersedes the original photosphere only inside the removed wedge.
    alpha=np.clip((np.sqrt(np.maximum(0,1-disk))-z)*r,0,1)*mask
    patch=Image.fromarray(np.uint8(np.clip(color,0,255)))
    im.paste(patch,(x0,y0),Image.fromarray(np.uint8(alpha*255)))

