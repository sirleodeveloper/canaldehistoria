# fio de fumaça: fluido 2D fino com duas camadas
import numpy as np,cv2,os
from scipy.ndimage import map_coordinates as mc
X,Z=288,768; os.makedirs('as/fx/fumo',exist_ok=True); r=np.random.default_rng(3); gz,gx=np.mgrid[0:Z,0:X].astype('f4'); kx=np.fft.rfftfreq(X)*2*np.pi; kz=np.fft.fftfreq(Z)*2*np.pi; K=(2-2*np.cos(kz))[:,None]+(2-2*np.cos(kx))[None]; K[0,0]=1
u=np.zeros((Z,X),'f4'); w=u.copy(); d=[u.copy(),u.copy()]; T=u.copy()
def adv(q): return mc(q,[gz-w,gx-u],order=1,mode='constant')
def ad3(q): return np.clip(mc(q,[gz-w,gx-u],order=3,mode='constant'),0,None)
for f in range(-150,90):
  for s in range(2):
    t=f+s/2; cx=X/2; 
    for i,(o,rr) in enumerate(((-5,2.1),(5,1.8))): d[i]=np.maximum(d[i],np.exp(-(((gx-cx-o-1.5*np.sin(t*.11+i))/rr)**2+((gz-22)/5)**2))*(1.1))
    T=np.maximum(T,np.exp(-(((gx-cx)/9)**2+((gz-20)/7)**2))); w+=.13*T; h=np.clip((gz-170)/320,0,1); u+=.055*h*np.sin(gz*.021-t*.16+2*np.sin(t*.031))+.03*h*np.sin(gz*.053-t*.27)
    c=(np.roll(w,-1,1)-np.roll(w,1,1)-np.roll(u,-1,0)+np.roll(u,1,0))*.5; a=np.abs(c); nx=(np.roll(a,-1,1)-np.roll(a,1,1)); nz=(np.roll(a,-1,0)-np.roll(a,1,0)); m=np.hypot(nx,nz)+1e-4; u+=-.10*nz/m*c*-1; w+=-.10*nx/m*c
    dv=u-np.roll(u,1,1)+w-np.roll(w,1,0); p=np.fft.irfft2(np.fft.rfft2(dv)/-K,s=dv.shape); u-=(np.roll(p,-1,1)-p).astype('f4'); w-=(np.roll(p,-1,0)-p).astype('f4'); e=np.clip(np.minimum(gx,X-1-gx)/20,0,1)*np.clip((Z-gz)/90,0,1); u,w=adv(u)*.997*e,adv(w)*.997*e; T=adv(T)*.992; d=[ad3(q)*.9975*e for q in d]
  if f>=0:
    q=cv2.resize((d[0]+d[1])[::-1].astype('f4'),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC).clip(0,1.5); z=np.linspace(1,0,q.shape[0])[:,None]; a=(1-np.exp(-q*1.1))*np.clip(1.15-z*.95,0,1); im=np.stack([a*.34,a*.36,a*.42],-1); cv2.imwrite(f'as/fx/fumo/{f:04d}.png',(np.concatenate([(im/4)**(1/2.2),a[...,None]*.55],-1)*65535).clip(0,65535).astype('u2'))
