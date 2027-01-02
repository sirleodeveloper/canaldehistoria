"""Fumaça volumétrica feita de baforadas: dezenas de bolas que nascem, freiam, incham e sobem, com relevo fino de ruído 3D.
baforada.py receita saida_dir  -> mesmos quadros .npz de fumaca3d.py (luz, ambiente, fogo, alfa), lidos por take.Fum.
Roda em minutos e dá volume mais natural que a simulação em malha pequena. fumaca3d.py continua valendo para chama (fogo)."""
import sys,os,math,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fumaca3d import *
NB=96
def _base(e,g):
    """ruído que se repete sem emenda"""
    p=torch.randn(1,1,e,e,e,generator=g); p=Fn.pad(p,(2,2,2,2,2,2),mode='circular'); q=Fn.interpolate(p,scale_factor=NB/e,mode='trilinear',align_corners=False)[0,0]; k=int(2*NB/e); q=q[k:k+NB,k:k+NB,k:k+NB]
    return q
class Ruido:
    def __init__(s,sem=1):
        g=torch.Generator().manual_seed(sem); n=lambda e:_base(e,g); b=lambda e:1-(n(e).abs()*1.15).clamp(0,1)
        bi=.50*b(4)+.27*b(8)+.15*b(16)+.08*b(32); fi=.45*n(6)+.30*n(12)+.25*n(24); bi=(bi-bi.mean())/bi.std(); fi=(fi-fi.mean())/fi.std(); v=torch.stack([bi,fi])[None]; s.v=Fn.pad(v,(1,1,1,1,1,1),mode='circular')
    def __call__(s,P):
        """P em voltas do ruído (…,3)"""
        u=(P-torch.floor(P))*NB+1; return Fn.grid_sample(s.v,(u/(NB+2)*2-1)[None],align_corners=False)[0]
def R(**k): return k
def lot(n,sem,f):
    r=np.random.default_rng(sem); return [f(r,i) for i in range(n)]
B=lambda p,v,r0,r1,b=0.,k=6.,inc=5.,cre=.25,q=0.,d=1.,sobe=.5,seca=.0:dict(p=np.array(p,'f4'),v=np.array(v,'f4'),r0=r0,r1=r1,b=b,k=k,inc=inc,cre=cre,q=q,d=d,sobe=sobe,seca=seca)
def esf(r,a=0.,b=math.pi): 
    t=r.uniform(0,2*math.pi); y=r.uniform(math.cos(b),math.cos(a)); s=math.sqrt(1-y*y); return np.array([s*math.cos(t),y,s*math.sin(t)])
def _exp(r,i):
    if i<46: n=esf(r,0,1.9); v=n*r.uniform(5,17)*np.array([1,1.05,1]); return B((0,1.5,0),v,.20,r.uniform(.55,.95),r.uniform(0,.05),6.5,6.,.20,q=r.uniform(.7,1.25),sobe=r.uniform(.5,1.3))
    n=esf(r,.1,1.4); v=n*r.uniform(14,20); return B((0,.7,0),v,.12,r.uniform(.35,.6),r.uniform(0,.03),6.5,5.,.25,q=.9,d=.7,sobe=.3,seca=.7)
def _can(r,i):
    a=i/52
    if i<52: v=np.array([-r.uniform(2,40)*(1-.35*r.random()),r.normal(0,1.6),r.normal(0,1.9)]); return B((3.7,2.1,0),v,.10,.34+abs(v[0])/40*.62*r.uniform(.7,1.2),r.uniform(0,.09),6.,5.,.20,q=r.uniform(.5,1.3)*(1 if abs(v[0])<26 else .5),sobe=r.uniform(.2,.7))
    return B((3.7,2.1,0),(-r.uniform(1,7),r.normal(.5,1.),r.normal(0,1.)),.10,r.uniform(.25,.5),r.uniform(.05,.5),4.,3.,.2,d=.7,sobe=.7)
def _poe(r,i):
    x=r.uniform(-2.3,2.3); z=r.uniform(-.8,.5); v=np.array([x*3.2+r.normal(0,2.2),(.2+5.2*r.random()**1.8)*(1-.1*abs(x)),r.uniform(-6,1)]); return B((x,.0,z),v,.14,r.uniform(.35,.85),r.uniform(0,.10),5.,3.6,.20,d=r.uniform(.45,.9),sobe=r.uniform(.0,.35),seca=r.uniform(.2,.7))
def _nuv(r,i):
    x=r.uniform(-3.1,3.1); y=i/150*9.6-.8+r.normal(0,.5); return B((x*1.1,y-2.6,1.5+r.normal(0,.7)),(r.normal(0,1.2),11.5+r.normal(0,2),-r.uniform(0,6)),.55,r.uniform(.8,1.35),r.uniform(0,.08)+.012*y,4.5,3.,.18,d=r.uniform(.6,1.),sobe=.7,seca=.12)
REC={ # malha, quadros, baforadas, relevo (ataca, escala em voltas/m), câmera
 'explosao':R(g=(80,96,64,.085),n=60,f=lot(64,5,_exp),rel=(.34,.16),escala=.24,esfria=3.4,solta=.62,cam=((0,3.9,-10.),(0,3.9,0),48,(360,560),15.)),
 'canhao':R(g=(112,64,48,.085),n=62,f=lot(72,2,_can),rel=(.32,.16),escala=.26,esfria=6.5,solta=.55,cam=((0,2.4,-9.),(0,2.4,0),56,(480,300),13.)),
 'poeira':R(g=(112,56,56,.085),n=62,f=lot(90,7,_poe),rel=(.38,.24),escala=.22,esfria=9.,solta=.45,cam=((0,1.9,-8.),(0,1.9,0),56,(480,300),7.5)),
 'nuvem':R(g=(72,96,56,.1),n=46,f=lot(150,4,_nuv),rel=(.34,.12),escala=.17,esfria=9.,solta=.25,cam=((0,4.,-7.5),(0,4.,2),58,(324,576),8.)),
}
def _borda(G):
    """some aos poucos antes de bater no limite da malha (menos no chão)"""
    z,y,x=G.hn; r=lambda n:(torch.minimum(torch.arange(n),torch.arange(n-1,-1,-1)).float()/14).clamp(0,1); t=(torch.arange(y-1,-1,-1).float()/30).clamp(0,1); return r(z)[:,None,None]*t[None,:,None]*r(x)[None,None]
def campo(G,c,t,N):
    X,Y,Z=G.pos(True); S=torch.zeros(G.hn); Q=torch.zeros(G.hn); nz_,ny_,nx_=G.hn; h=G.dx/G.k; sub=0; pes=0
    F=torch.full(G.hn,-1.)
    for b in c['f']:
        u=t-b['b']
        if u<=0: continue
        e=(1-math.exp(-b['k']*u))/b['k']; p=b['p']+b['v']*e; p=p+np.array([0,b['sobe']*u,0],'f4'); r=b['r0']+b['r1']*(1-math.exp(-b['inc']*u))+b['cre']*u*.5; L=r*1.35; dens=b['d']*math.exp(-b['seca']*u*1.6)*min(1,u*30+.3)
        i0=[int((p[0]-L)/h+nx_/2),int((p[1]-L)/h),int((p[2]-L)/h+nz_/2)]; i1=[int((p[0]+L)/h+nx_/2)+1,int((p[1]+L)/h)+1,int((p[2]+L)/h+nz_/2)+1]; l=(nx_,ny_,nz_); i0=[max(0,a) for a in i0]; i1=[min(a,m) for a,m in zip(i1,l)]
        if any(a>=z for a,z in zip(i0,i1)): continue
        s=(slice(i0[2],i1[2]),slice(i0[1],i1[1]),slice(i0[0],i1[0])); d=((X[s]-p[0])**2+(Y[s]-p[1])**2+(Z[s]-p[2])**2).sqrt()/r; v=(1-d)*dens; k=.18; a,bb=F[s],v; m=(.5+.5*(bb-a)/k).clamp(0,1); F[s]=a+(bb-a)*m+k*m*(1-m)*.9
        if b['q']: Q[s]=torch.maximum(Q[s],(1.15-d).clamp(0,1)*b['q']*math.exp(-c['esfria']*u))
    m=F>-.55; P=torch.stack([X,Y,Z],-1); inch=.62+.5*(1-math.exp(-4*t)); P=P/inch-torch.tensor([0.,.55*t,0.]); n1=N(P*c['escala']); n2=N(P*c['escala']*2.7+.37+.05*t); a,f=c['rel']; g=min(1,.55+t*.9)
    D=F+g*(a*.55*n1[0]+a*.20*n2[0])-f*g*(.35*n1[1]+.28*n2[1]).clamp(min=-.2)-.10*min(1,t*1.2); lg=.34+c['solta']*t; d=((D+.06*t)/lg).clamp(0,1)*m; d=d*d*(3-2*d)*c.setdefault('borda',_borda(G))
    hot=(Q*1.9-.30-.24*n1[0]-.20*n2[0]).clamp(0,2.4)*(Q>0.01); G.d=d*1.15*(.75+.25*n2[1].clamp(-1,1))*(1-.75*hot.clamp(0,1))*math.exp(-c['solta']*t*.55); G.f=hot*d*2.1; return G
if __name__=='__main__':
    nm,o=sys.argv[1],sys.argv[2]; torch.set_num_threads(int(os.environ.get('NT','1'))); c=REC[nm]; nx,ny,nz,dx=c['g']; G=Gas(nx,ny,nz,dx,alta=2,semente=3); N=Ruido(2); os.makedirs(o,exist_ok=True); passo=int(os.environ.get('PASSO','1')); t0=time.time(); pv=[]; (olho,alvo,cp,(w,h),fo)=c['cam']
    for i in range(0,c['n'],passo):
        q=campo(G,c,(i+.6)/30,N).foto(w,h,olho,alvo,cp,forca=fo,passos=110); salva(o,i,q)
        if i%max(passo,c['n']//11)==0 or i==1: pv.append(np.load(f'{o}/{i:03d}.npz')['a'][::1,::1])
    previa(pv,f'{o}/previa.jpg'); print('OK',nm,round(time.time()-t0))
