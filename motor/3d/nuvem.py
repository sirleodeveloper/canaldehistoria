# nuvens volumétricas em numpy: densidade por ruído -> sombra do sol por varredura -> espalhamento múltiplo aproximado -> integração ao longo da vista
import numpy as np,cv2,sys,time
from scipy.ndimage import map_coordinates
def noise3(shape,cell,rng):
  from scipy.ndimage import gaussian_filter
  q=max(1.,cell/2.6); g=[int(s/q)+10 for s in shape]; r=gaussian_filter(rng.standard_normal(g).astype('f4'),1.25,truncate=3); r/=r.std(); o=r
  for ax,s in enumerate(shape):
    x=np.arange(s)/q+4; i=x.astype(int); f=(x-i).astype('f4'); sh=[1,1,1]; sh[ax]=-1; f=f.reshape(sh); o=np.take(o,i,ax)*(1-f)+np.take(o,i+1,ax)*f
  return o
def fb(shape,cell,rng,octv=5,gain=.5,bil=False):
  o=0;a=1;t=0
  for _ in range(octv):
    if cell<1.6: break
    n=noise3(shape,cell,rng); o=o+a*((1-1.55*np.abs(n)) if bil else n); t+=a*a; a*=gain; cell/=2.03
  return o/np.sqrt(t)
def sweep(d,dx,dy):
  """profundidade óptica até o sol; d[x,y,z], sol acima; dx,dy = deslocamento em voxels por fatia"""
  T=np.zeros_like(d); cur=np.zeros(d.shape[:2],'f4'); M=np.float32([[1,0,0],[0,1,0]]); M[0,2]=-dy; M[1,2]=-dx
  for k in range(d.shape[2]-1,-1,-1):
    T[:,:,k]=cur+.5*d[:,:,k]; cur=cv2.warpAffine(cur+d[:,:,k],M,(d.shape[1],d.shape[0]),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
  return T
def shade(d,dx,dy,view,sun,amb_hi,amb_lo,k=1.,g=1.):
  sl=np.sqrt(1+dx*dx+dy*dy); tau=sweep(d,dx,dy)*sl*k; L=sum(b*np.exp(-tau*a) for a,b in((1,.80),(.35,.32),(.11,.16),(.03,.05)))*g; up=np.cumsum(d[:,:,::-1],2)[:,:,::-1]*k; A=.16+.84*np.exp(-up*.22)
  if view=='top': o=np.cumsum(d[:,:,::-1],2)[:,:,::-1]-d; ax=2
  else: o=np.cumsum(d,1)-d; ax=1
  w=np.exp(-o*k)*(1-np.exp(-d*k)); al=1-np.exp(-d.sum(ax)*k); zz=np.linspace(0,1,d.shape[2],dtype='f4')[None,None]
  out=[((L*sun[c]+A*(amb_lo[c]+(amb_hi[c]-amb_lo[c])*zz))*w).sum(ax) for c in range(3)]; return np.stack(out,-1),al
def save(rgb,a,p): # alfa direto, sRGB linear guardado em EXR-like 16 bits com gama 2.2
  c=rgb/np.maximum(a,1e-4)[...,None]; im=np.concatenate([np.clip(c[...,::-1]/2.2,0,1)**(1/2.2),a[...,None]],-1); cv2.imwrite(p,(im*65535).astype('u2'))
def side(i,sun=(1.9,1.12,.60),hi=(.24,.30,.48),lo=(.12,.11,.19),tag='side',N=620):
  rng=np.random.default_rng(40+i); ar=[(1.,.5),(1.,.34),(.72,.55),(1.,.26),(.85,.45),(1.,.42)][i%6]; X,Z=int(N*1.1),int(N*.62); Y=150; sh=(X,Y,Z)
  x=np.linspace(-1.1,1.1,X,dtype='f4')[:,None,None]; y=np.linspace(-1,1,Y,dtype='f4')[None,:,None]; z=np.linspace(-.62,.62,Z,dtype='f4')[None,None]
  c=-1.; base=-.30*ar[1]/.5
  for _ in range(9+i%3): # bolhas que formam o cúmulo
    px=rng.uniform(-.72,.72)*ar[0]; r=rng.uniform(.20,.40)*(1-.45*abs(px))*(.55+ar[1]); pz=base+r*rng.uniform(.25,.95); py=rng.uniform(-.35,.35); c=np.maximum(c,1-np.sqrt((x-px)**2+(y*.55-py)**2+((z-pz)*1.1)**2)/r)
  f=fb(sh,N/9,rng,6,.56,True); e=fb(sh,N/26,rng,4,.6); d=c+.30*f+.10*e-.16; d=d*np.clip((z-base+.06+.05*noise3((X,Y,1),N/7,rng))/.16,0,1); edge=np.clip((1.08-np.abs(x))/.15,0,1); d=np.clip(d/.16,0,1)*edge*.085*600/N
  rgb,a=shade(d.astype('f4'),-1.35,.55,'side',sun,hi,lo); save(np.flip(rgb.transpose(1,0,2),0),np.flip(a.T,0),f'as/cl/{tag}{i}.png')
def top(tag,seed,cover,sun=(2.3,1.55,.98),hi=(.26,.36,.58),lo=(.14,.20,.36),X=720,Y=1360,Z=60):
  rng=np.random.default_rng(seed); k2=fb((X,Y,1),240,rng,3)*.8+fb((X,Y,1),88,rng,3)*.55; f=fb((X,Y,Z),46,rng,5,.56,True); z=np.linspace(0,1,Z,dtype='f4')[None,None]
  h=np.clip((k2-cover)*.55,-1,1.05); d=h-z*.95+.26*f; d=d*np.clip(z/.06,0,1); d=np.clip(d/.18,0,1)*.125; rgb,a=shade(d.astype('f4'),1.25,.45,'top',sun,hi,lo,1.); save(np.flip(rgb.transpose(1,0,2),0),np.flip(a.T,0),f'as/cl/{tag}.png')
if __name__=='__main__':
  for w in sys.argv[1:]:
    t=time.time(); exec(w); print(w,round(time.time()-t,1),flush=True)
