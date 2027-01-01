# fluido 3D (torch): advecção MacCormack, empuxo, combustão, confinamento de vorticidade, pressão por FFT; render por integração direta
import torch,torch.nn.functional as F,numpy as np,cv2,sys,os,time,math
torch.set_num_threads(4); torch.set_grad_enabled(False)
kind,sc,nf=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); skip=int(sys.argv[4]) if len(sys.argv)>4 else 0
dims={'fogo':(144,72,224),'bola':(200,120,232)}[kind]; X,Y,Z=[int(round(d*sc/8)*8) for d in dims]; h=1/sc
out=f'as/fx/{kind}{"" if sc>=.9 else "_p"}'; os.makedirs(out,exist_ok=True); g=torch.Generator().manual_seed(4)
gz,gy,gx=torch.meshgrid(torch.arange(Z)*1.,torch.arange(Y)*1.,torch.arange(X)*1.,indexing='ij')
kx,ky,kz=[torch.fft.fftfreq(n)*2*math.pi for n in(X,Y,Z)]; kx=torch.fft.rfftfreq(X)*2*math.pi; K2=(2-2*torch.cos(kz))[:,None,None]+(2-2*torch.cos(ky))[None,:,None]+(2-2*torch.cos(kx))[None,None]; K2[0,0,0]=1
def samp(q,x,y,z): G=torch.stack([x/(X-1)*2-1,y/(Y-1)*2-1,z/(Z-1)*2-1],-1)[None]; G=G[0].reshape(4,Z//4,Y,X,3); return F.grid_sample(q[None].expand(4,-1,-1,-1,-1),G,mode='bilinear',padding_mode='border',align_corners=True).permute(1,0,2,3,4).reshape(-1,Z,Y,X)
def adv(q,u,dt,mac=True):
  a=samp(q,gx-dt*u[0],gy-dt*u[1],gz-dt*u[2])
  if not mac: return a
  b=samp(a,gx+dt*u[0],gy+dt*u[1],gz+dt*u[2]); r=a+.5*(q-b); mx=F.max_pool3d(a[None],3,1,1)[0]; mn=-F.max_pool3d(-a[None],3,1,1)[0]; return torch.minimum(torch.maximum(r,mn),mx)
def proj(u):
  d=(u[0]-torch.roll(u[0],1,2))+(u[1]-torch.roll(u[1],1,1))+(u[2]-torch.roll(u[2],1,0)); p=torch.fft.irfftn(torch.fft.rfftn(d)/-K2,s=d.shape); u[0]-=torch.roll(p,-1,2)-p; u[1]-=torch.roll(p,-1,1)-p; u[2]-=torch.roll(p,-1,0)-p; return u
def vort(u,eps):
  D=lambda q,a:(torch.roll(q,-1,a)-torch.roll(q,1,a))*.5
  w=torch.stack([D(u[2],1)-D(u[1],0),D(u[0],0)-D(u[2],2),D(u[1],2)-D(u[0],1)]); m=w.norm(dim=0); n=torch.stack([D(m,2),D(m,1),D(m,0)]); n/=n.norm(dim=0)+1e-4; return u+eps*torch.cross(n,w,dim=0)
def noise(c): n=torch.randn(1,1,int(Z/c)+2,int(Y/c)+2,int(X/c)+2,generator=g); return F.interpolate(n,size=(Z,Y,X),mode='trilinear')[0,0]
U=torch.zeros(3,Z,Y,X); S=torch.zeros(3,Z,Y,X) # calor, combustível, fumaça
edge=torch.clamp(torch.minimum(torch.minimum(gx,X-1-gx),torch.minimum(gy,Y-1-gy))/(7*sc),0,1)*torch.clamp((Z-1-gz)/(22*sc),0,1)
def blob(cx,cy,cz,rx,ry,rz): return torch.clamp(1.25-torch.sqrt(((gx/X-cx)*X/(rx*sc))**2+((gy/Y-cy)*Y/(ry*sc))**2+((gz-cz*sc)/(rz*sc))**2),0,1)
if kind=='fogo': bed=torch.clamp(blob(.5,.5,7,50,17,9)*1.6,0,1)
else: P=[((.5,.5,46),(25,24,19),0,13,(0,0,5)),((.36,.5,42),(17,17,15),3,16,(-5,0,3)),((.66,.5,44),(18,17,15),5,19,(5,0,3.4)),((.5,.45,36),(44,18,11),12,70,(0,0,1.2))]; div=[b for b in P]
n1,n2=noise(15*sc),noise(15*sc)
def ramp(T):
  T=T.clamp(0,1.6); return torch.stack([3.4*torch.clamp(T*1.3-.12,0)**1.7,1.25*torch.clamp(T*1.2-.26,0)**2.3,.30*torch.clamp(T*1.1-.50,0)**3.2])
def render(f):
  T,_,sm=S; d=(sm*.055*h).clamp(0,1)
  fl=torch.clamp(T-.16,0)*1.0; em=ramp(T)*(.050 if kind=='fogo' else .055)*h*torch.clamp((T-.14)/.16,0,1); ex=d+.045*h*torch.clamp(T,0,1)
  tr=torch.exp(-(torch.cumsum(ex,1)-ex)); a=1-torch.exp(-ex.sum(1))
  # luz do fogo espalhada na fumaça + luz fraca do céu
  lo=F.avg_pool3d(em[None],4,4)[0]; 
  for _ in range(6): lo=F.avg_pool3d(lo[None],3,1,1)[0]
  lit=F.interpolate(lo[None],size=(Z,Y,X),mode='trilinear')[0]*(6./h*.13); up=torch.exp(-torch.flip(torch.cumsum(torch.flip(d,[0]),0),[0])*.9); amb=torch.tensor([.055,.065,.085])[:,None,None,None]*up*(1. if kind=='bola' else .4)
  c=((em+(lit*.55+amb)*d)*tr).sum(2); im=torch.cat([c.flip(0),a[None]],0).flip(1).permute(1,2,0).numpy(); im[...,:3]=(np.clip(im[...,:3]/4,0,1))**(1/2.2); im=cv2.resize(im,None,fx=3*h if sc<1 else 3,fy=3*h if sc<1 else 3,interpolation=cv2.INTER_CUBIC).clip(0,1); cv2.imwrite(f'{out}/{f:04d}.png',(im*65535).astype('u2'))
t0=time.time(); sub=2
for f in range(-skip,nf):
  for q in range(sub):
    dt=1/sub*sc; t=f+q/sub
    if f%5==0 and q==0: n1,n2=.5*n1+.9*noise(13*sc),.5*n2+.9*noise(20*sc)
    if kind=='fogo': s_=bed*(.75+.55*n1).clamp(0,1.6); S[1]=torch.maximum(S[1],s_*1.15); S[0]=torch.maximum(S[0],s_*.45)
    else:
      for c_,r_,a,b,v in P:
        if a<=t<b: k=1-.5*(t-a)/(b-a); s_=blob(*c_,*r_)*(.8+.5*n1).clamp(0,1.6)*k; S[1]=torch.maximum(S[1],s_*1.9); S[0]=torch.maximum(S[0],s_*.9); m=(s_>.05)*.5; U[0]+=m*(v[0]-U[0])*.5+s_*n1*.5; U[1]+=s_*n2*.5; U[2]+=m*(v[2]-U[2])*.5
      if t<15: ex=blob(.5,.5,46,40,36,32)*(.34*(1-t/15)); r=torch.stack([gx-X*.5,gy-Y*.5,gz-46*sc]); U+=r/(r.norm(dim=0)+4)*ex*7
    burn=torch.minimum(S[1],(.055 if kind=='fogo' else .042)*(S[0]>.12)*1.*torch.ones_like(S[1])/sub*2); S[1]-=burn; S[0]+=burn*(3.0 if kind=='fogo' else 2.9); S[2]+=burn*(1.3 if kind=='fogo' else 4.2); S[0]-=(.050 if kind=='fogo' else .026)*(S[0]/.9).clamp(0)**2.2/sub*2+.0045; S[0].clamp_(0,1.7); S[2]*=(.975 if kind=='fogo' else .9955)
    U[2]+=dt*((.62 if kind=='fogo' else .52)*S[0]*1.25-.002*S[2]); U[0]+=dt*.035*n1*(S[0]>.15); U[1]+=dt*.035*n2*(S[0]>.15); U=vort(U,.26 if kind=='fogo' else .30); U=proj(U); U[2][:1]=0; U*=edge*.5+.5; U=adv(U,U,dt,False)*.9985; S=adv(S,U,dt); S*=edge; S.clamp_(0)
  if f>=0: render(f)
  if f%10==0: print(f,round(time.time()-t0),'umax %.1f T %.2f'%(U.abs().max(),S[0].max()),flush=True)
