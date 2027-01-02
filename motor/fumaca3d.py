"""Simulador de fumaça e fogo em 3D, com luz e sombra dentro da nuvem.
fumaca3d.py receita saida_dir  -> quadros .npz com 4 camadas: luz (lado iluminado), ambiente, fogo, alfa
Cada receita descreve fontes, câmera e luz. Só precisa rodar uma vez: o resultado vira biblioteca do canal."""
import torch,math,sys,os,time,numpy as np,cv2
import torch.nn.functional as Fn
torch.set_grad_enabled(False); torch.set_flush_denormal(True)
def lin(n): return (torch.arange(n,dtype=torch.float32)+.5)/n*2-1
class Gas:
    """eixos: x=para o lado, y=altura, z=fundo. tamanho em metros; velocidades em m/s"""
    def __init__(s,nx,ny,nz,dx,alta=2,chao=True,semente=0):
        s.n=(nz,ny,nx); s.dx=dx; s.k=alta; s.chao=chao; s.g=torch.Generator().manual_seed(semente); s.v=torch.zeros(3,*s.n); s.T=torch.zeros(s.n); s.hn=tuple(i*alta for i in s.n); s.d=torch.zeros(s.hn); s.f=torch.zeros(s.hn)
        s.base=s.malha(s.n); s.hbase=s.malha(s.hn); k=[torch.fft.fftfreq(i)*2*math.pi for i in s.n[:2]]+[torch.fft.rfftfreq(nx)*2*math.pi]; s.K=torch.stack(torch.meshgrid(*k,indexing='ij')); s.K2=(s.K**2).sum(0); s.K2[0,0,0]=1
        z,y,x=s.n; s.esc=torch.tensor([2/(x*dx),2/(y*dx),2/(z*dx)]); s.borda=torch.ones(s.n)
        for a,m in((0,z),(1,y),(2,x)):
            r=torch.clamp(torch.minimum(torch.arange(m),torch.arange(m-1,-1,-1)).float()/5,0,1)
            if a==1 and chao: r=torch.clamp(torch.arange(m-1,-1,-1).float()/5,0,1)
            s.borda*=r.view([-1 if i==a else 1 for i in range(3)])
        s.tur=[s.ruido(e) for e in(5,11,22)]
    def malha(s,n): z,y,x=torch.meshgrid(*[lin(i) for i in n],indexing='ij'); return torch.stack([x,y,z],-1)
    def pos(s,alta=False): b=s.hbase if alta else s.base; z,y,x=s.n; return b[...,0]*x*s.dx/2,(b[...,1]+1)*y*s.dx/2,b[...,2]*z*s.dx/2
    def ruido(s,e):
        """redemoinho pronto (rotacional de ruído), em malha alta"""
        p=torch.randn(1,3,*[max(4,i//e*2) for i in s.hn],generator=s.g); p=Fn.interpolate(p,size=s.hn,mode='trilinear',align_corners=False)[0]; g=lambda a,d:(torch.roll(a,-1,d)-torch.roll(a,1,d))*.5
        c=torch.stack([g(p[2],1)-g(p[1],0),g(p[0],0)-g(p[2],2),g(p[1],2)-g(p[0],1)]); return c/c.pow(2).sum(0).mean().sqrt()
    def leva(s,q,v,base,dt): b=base-(v.permute(1,2,3,0)*s.esc*dt); return Fn.grid_sample(q[None],b[None],mode='bilinear',padding_mode='zeros',align_corners=False)[0]
    def mac(s,q,v,base,dt):
        """transporte com correção de erro: mantém detalhe fino"""
        a=s.leva(q,v,base,dt); r=s.leva(a,v,base,-dt); c=a+.5*(q-r); return torch.minimum(torch.maximum(c,a*.80),a*1.25+.01)
    def passo(s,dt,fontes,t,sobe=3.,peso=.4,conf=.25,tur=.35,some=.25,esfria=1.2,queima=2.2,arrasto=.15,infla=3.,vento=(0,0,0)):
        x,y,z=s.pos(); X,Y,Z=s.pos(True)
        for o in fontes:
            if not o['t0']<=t<=o['t1']: continue
            e=o.get('esc',(1,1,1)); R=lambda a,b,c:torch.sqrt(((a-o['p'][0])/e[0])**2+((b-o['p'][1])/e[1])**2+((c-o['p'][2])/e[2])**2)/o['r']
            m=torch.clamp(1.3-R(x,y,z),0,1); w=torch.tensor(o['v']).view(3,1,1,1)*(1+.5*torch.randn(3,1,1,1,generator=s.g)*.3); rad=torch.stack([x-o['p'][0],y-o['p'][1],z-o['p'][2]])/o['r']*o.get('abre',0.)
            s.v=s.v*(1-m)+(w+rad)*m; s.T=torch.maximum(s.T,m*o.get('temp',1.)); n=(1+.9*s.tur[1][0]*.5+.6*s.tur[0][1]*.5).clamp(0,2); M=torch.clamp(1.25-R(X,Y,Z)-.25*s.tur[1][1]*.3,0,1)*n; s.d=torch.maximum(s.d,M*o.get('den',1.)); s.f=torch.maximum(s.f,M*o.get('fogo',0.))
        dl=Fn.interpolate(s.d[None,None],size=s.n,mode='trilinear',align_corners=False)[0,0]; s.v[1]+=dt*(sobe*s.T-peso*dl)
        for i in range(3): s.v[i]+=dt*vento[i]*torch.clamp(dl,0,1)
        g=lambda a,d:(torch.roll(a,-1,d)-torch.roll(a,1,d))/(2*s.dx); w=torch.stack([g(s.v[2],1)-g(s.v[1],0),g(s.v[0],0)-g(s.v[2],2),g(s.v[1],2)-g(s.v[0],1)]); l=w.pow(2).sum(0).sqrt(); N=torch.stack([g(l,2),g(l,1),g(l,0)]); N/=N.pow(2).sum(0).sqrt()+1e-4; s.v+=dt*conf*8*s.dx*torch.cross(N,w,dim=0)
        s.v*=1-arrasto*dt
        # incompressível (resolvido de uma vez por Fourier)
        V=torch.fft.rfftn(s.v,dim=(1,2,3)); k=(s.K[2],s.K[1],s.K[0]); al=torch.fft.rfftn(infla*s.dx*Fn.avg_pool3d(Fn.avg_pool3d(s.f[None,None].clamp(0,1.5),s.k),5,1,2)[0,0],dim=(0,1,2)); dv=(sum(k[i]*V[i] for i in range(3))+1j*al)/s.K2
        for i in range(3): V[i]-=k[i]*dv
        s.v=torch.fft.irfftn(V,s=s.n,dim=(1,2,3))*s.borda
        if s.chao: s.v[1,:,0]=s.v[1,:,0].clamp(min=0)
        # parte fina: velocidade ampliada + redemoinhos proporcionais à velocidade local
        H=Fn.interpolate(s.v[None],size=s.hn,mode='trilinear',align_corners=False)[0]; sp=H.pow(2).sum(0).sqrt().clamp(.15,9); ph=.5+.5*math.sin(t*3.); H+=tur*sp*(.12*s.tur[0]*(1-ph)+.45*s.tur[1]*(.9-.4*ph)+.9*s.tur[2]*(.5+.4*ph))
        q=s.mac(torch.stack([s.d,s.f]),H,s.hbase,dt); s.d=q[0].clamp(0)*math.exp(-some*dt); s.f=(q[1]-dt*queima*(.25+q[1]*.75)).clamp(0); s.d=torch.maximum(s.d,(q[1]>.02)*(q[1]-s.f)*0+s.d); s.v=s.leva(s.v,s.v,s.base,dt); s.T=s.leva(s.T[None],s.v,s.base,dt)[0]*math.exp(-esfria*dt)
    def foto(s,w,h,olho,alvo,campo,luz=(-.6,.8,-.5),forca=14.,passos=84,fogo_luz=1.):
        """câmera em perspectiva. devolve h×w×4: luz, ambiente, fogo, alfa"""
        z,y,x=s.n; Lx,Ly,Lz=x*s.dx/2,y*s.dx,z*s.dx/2; esc=torch.tensor([Lx,Ly/2,Lz]); cen=torch.tensor([0,Ly/2,0]); nr=lambda v:v/v.norm()
        o=torch.tensor(olho,dtype=torch.float32); f=nr(torch.tensor(alvo,dtype=torch.float32)-o); r=nr(torch.cross(f,torch.tensor([0,1.,0]),dim=0)); u=torch.cross(r,f,dim=0)
        # sombra: caminho da luz, em malha girada
        l=nr(torch.tensor(luz,dtype=torch.float32)); a=nr(torch.cross(l,torch.tensor([0,1.,.02]),dim=0)); b=torch.cross(a,l,dim=0); R=float(esc.norm()); n=84; G=torch.meshgrid(lin(n),lin(n),lin(n),indexing='ij'); P=cen+R*(-G[0][...,None]*l+G[1][...,None]*b+G[2][...,None]*a); S=Fn.grid_sample(s.d[None,None],((P-cen)/esc)[None],align_corners=False,padding_mode='zeros')[0,0]; S=torch.exp(-torch.cumsum(S,0)*(2*R/n)*forca*.42)
        # céu: quanto de ambiente chega de cima
        q=torch.flip(torch.cumsum(torch.flip(Fn.avg_pool3d(s.d[None,None],s.k)[0,0],[1]),1),[1]); A=torch.exp(-q*s.dx*forca*.16)[None,None]
        gl=Fn.avg_pool3d(s.f[None,None],s.k); gl=Fn.avg_pool3d(Fn.avg_pool3d(gl,9,1,4),9,1,4)
        t_=math.tan(math.radians(campo/2)); yy,xx=torch.meshgrid(-lin(h)*t_*h/w,lin(w)*t_,indexing='ij'); dr=f+xx[...,None]*r+yy[...,None]*u; dr/=dr.norm(dim=-1,keepdim=True)
        iv=1/torch.where(dr.abs()<1e-6,torch.full_like(dr,1e-6),dr); t1=(cen-esc-o)*iv; t2=(cen+esc-o)*iv; tn=torch.minimum(t1,t2).amax(-1).clamp(min=.02); tf=torch.maximum(t1,t2).amin(-1); ok=tf>tn; dt=((tf-tn).clamp(0)/passos); j=torch.rand(h,w,generator=s.g)
        X,Y,Z=s.pos(True); P=torch.stack([X,Y,Z],-1)-cen; cl=torch.stack([(P*a).sum(-1),(P*b).sum(-1),-(P*l).sum(-1)],-1)/R; sh=Fn.grid_sample(S[None,None],cl[None],align_corners=False,padding_mode='border')[0,0]; up=lambda q:Fn.interpolate(q,size=s.hn,mode='trilinear',align_corners=False)[0,0]
        vol=torch.stack([s.d,s.d*sh,s.d*up(A),s.d*up(gl)*fogo_luz*3,s.f.clamp(0)**1.5])[None]; tr=torch.ones(h,w); out=torch.zeros(4,h,w)
        # só calcula onde há fumaça e onde ainda passa luz
        q=8; oc=Fn.max_pool3d((s.d+s.f)[None,None],q,q,ceil_mode=True); oc=(Fn.max_pool3d(oc,3,1,1)[0,0]>1e-3); oz,oy,ox=oc.shape; oc=oc.reshape(-1); nh=torch.tensor([s.hn[2],s.hn[1],s.hn[0]])/q; lim=torch.tensor([ox-1,oy-1,oz-1]); tr=tr.reshape(-1); out=out.reshape(4,-1); dr=dr.reshape(-1,3); tn,dt,j,ok=[k.reshape(-1) for k in(tn,dt,j,ok)]; viv=ok.nonzero()[:,0]
        for i in range(passos):
            if i%8==7: viv=viv[tr[viv]>.006]
            if not len(viv): break
            u=(o+dr[viv]*(tn[viv]+dt[viv]*(i+j[viv]))[:,None]-cen)/esc; c=((u*.5+.5)*nh).long().clamp(min=0); c=torch.minimum(c,lim); m=oc[c[:,2]*oy*ox+c[:,1]*ox+c[:,0]].nonzero()[:,0]
            if not len(m): continue
            k=viv[m]; d=Fn.grid_sample(vol,u[m][None,None,None],align_corners=False,padding_mode='zeros')[0,:,0,0]; T=tr[k]; D=dt[k]; e=torch.exp(-d[0]*D*forca); w_=T*(1-e)/(d[0]+1e-5); out[0,k]+=w_*d[1]; out[1,k]+=w_*d[2]; out[2,k]+=T*d[4]*D*9+w_*d[3]; tr[k]=T*e
        out[3]=1-tr; return out.reshape(4,h,w).permute(1,2,0).numpy()
def salva(o,i,q): np.savez_compressed(f'{o}/{i:03d}.npz',a=(np.clip(q,[0,0,0,0],[1,1,4,1])*np.array([255,255,63.75,255])+.5).astype('u1'))
def cor(q,luz=(1.,.97,.93),amb=(.34,.36,.40),fogo=1.):
    """prévia em cores (BGR) sobre fundo escuro"""
    f=q[...,2:3]; c=q[...,:1]*np.array(luz)[::-1]*.9+q[...,1:2]*np.array(amb)[::-1]; return c+np.stack([(f[...,0]*.22)**1.9,(f[...,0]*.55)**1.35,(f[...,0]*1.0)**.9],-1)*fogo
def previa(fs,o,bg=.12):
    I=[]
    for q in fs: q=q.astype('f4')/np.array([255,255,63.75,255]); I.append(np.clip(bg*(1-q[...,3:])+cor(q),0,1)**.8)
    while len(I)%6: I.append(I[0]*0)
    cv2.imwrite(o,np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)])*255)
# ---- receitas: malha, fontes, passo, câmeras
def R(**k): return k
J=lambda p,r,v,t0,t1,**k:dict(p=p,r=r,v=v,t0=t0,t1=t1,**k)
REC={
 'canhao':R(g=(104,60,56,.085),n=62,f=[J((-3.6+.55*i,2.+.1*math.sin(i*2),.1*math.cos(i*3)),.30+.055*i,(30.-3.2*i,.4,0.),.011*i,.05+.016*i,den=2.,temp=1.1,fogo=1.3-.14*i,abre=3.) for i in range(7)]+[J((-3.5,2.,0),.36,(9.,1.,0.),.08,.34,den=1.5,temp=.9,fogo=.3)],p=dict(sobe=2.2,some=.30,tur=.40,queima=9.,infla=5.),cam={'lado':((.4,2.3,-9.),(.4,2.3,0),54,(360,360),14.)}),
 'boca':R(g=(72,72,104,.085),n=46,f=[J((0,3.,3.4),.34,(0,.2,-24.),0,.10,den=2.2,temp=1.1,fogo=1.8),J((0,3.,2.9),.26,(0,0,-34.),0,.07,den=1.6,temp=1.,fogo=2.),J((0,3.,3.5),.4,(0,1.,-9.),.08,.34,den=1.6,temp=.9)],p=dict(sobe=1.6,some=.15,tur=.42,queima=9.,infla=4.),cam={'frente':((0,3.,-5.6),(0,3.05,3),62,(288,512),13.)}),
 'poeira':R(g=(112,48,72,.085),n=62,chao=True,f=[J((x,.18,z),.34,(x*2.2+.5*math.sin(x*5),1.4,z*2.-3.5),0,.13,den=1.7,temp=.15,abre=2.,esc=(1,.7,1)) for x in(-2.4,-1.6,-.8,0,.8,1.6,2.4) for z in(-.9,.6)],p=dict(sobe=.5,peso=.25,some=.38,tur=.30),cam={'frente':((0,1.5,-8.),(0,1.5,0),50,(360,400),11.)}),
 'explosao':R(g=(72,104,72,.08),n=54,f=[J((0,.6,0),.62,(0,9.,0),0,.14,den=1.6,temp=2.,fogo=2.4,abre=5.),J((.5,.5,-.2),.42,(6.,7.,-2),.02,.15,den=1.4,temp=2.,fogo=2.2,abre=4.),J((-.55,.5,.1),.42,(-6.5,6.,1),.04,.16,den=1.4,temp=2.,fogo=2.2,abre=4.)],p=dict(sobe=4.5,some=.18,tur=.34,queima=5.,esfria=.7,infla=4.),cam={'frente':((0,3.9,-10.),(0,3.9,0),48,(300,468),13.)}),
 'fogo':R(g=(48,88,40,.05),n=64,aq=40,f=[J((0,.14,0),.52,(0,2.4,0),0,99,den=.05,temp=1.9,fogo=1.5,esc=(1,.35,.7))],p=dict(sobe=8.5,some=2.2,tur=.42,queima=2.1,esfria=1.1,conf=.5),cam={'frente':((0,1.9,-5.),(0,1.9,0),40,(240,452),8.)}),
 'nuvem':R(g=(80,80,64,.1),n=46,f=[J((x,y,1.6),.95,(x*-.5,.4,-5.5),0,.5,den=1.5,temp=.7,abre=1.5) for x in(-2.6,-.9,.9,2.6) for y in(1.2,3.2,5.4,7.)],p=dict(sobe=1.0,some=.05,tur=.30),cam={'frente':((0,4.,-7.5),(0,4.,2),56,(288,512),9.)}),
}
if __name__=='__main__':
    nm,o=sys.argv[1],sys.argv[2]; torch.set_num_threads(int(os.environ.get('NT','1'))); c=REC[nm]; nx,ny,nz,dx=c['g']; G=Gas(nx,ny,nz,dx,alta=int(os.environ.get('ALTA','2')),chao=c.get('chao',True),semente=3); sub=2; t=0.; os.makedirs(o,exist_ok=True); t0=time.time(); pv=[]; aq=c.get('aq',0); lim=int(os.environ.get('LIM','999'))
    for i in range(-aq,min(lim,c['n'])):
        for _ in range(sub): G.passo(1/30/sub,c['f'],t,**c['p']); t+=1/30/sub
        if i<0: continue
        for k,(olho,alvo,cp,(w,h),fo) in c['cam'].items():
            q=G.foto(w,h,olho,alvo,cp,forca=fo); salva(o,i,q)
            if i%max(1,min(lim,c['n'])//12)==0: pv.append(np.load(f'{o}/{i:03d}.npz')['a'][::2,::2])
        if i%20==0: print(nm,i,round(time.time()-t0),flush=True)
    previa(pv,f'{o}/previa.jpg'); print('OK',nm,round(time.time()-t0))
