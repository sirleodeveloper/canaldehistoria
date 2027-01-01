import sys; sys.path.insert(0,'../../../.claude/skills/claude-drawing-skill/lib')
import numpy as np,cv2,os
os.environ['INKPAINT_FONT_CHANCERY']='fonts/belle.ttf'
from codex import Codex
from core import spline,curve
class TC(Codex):
    """Codex que também guarda QUANDO cada pixel recebeu tinta (tmap), para o desenho se fazer sozinho"""
    def __init__(s,W,H,seed=1,ss=2):
        super().__init__(W,H,seed=seed,ss=ss); s.sheet(margin=(-60,-60),lost_corner=None,stains=[],foxing=0,edges=0,age=0)
        s.mask[:]=1; s.base[:]=s.base.mean((0,1)); s.tm=np.full((H,W),1e9,'f4'); s.T=0.; s.sp=1.; s.groove[:]=0
    def _deposit(s,strokes,medium='ink',strength=1.):
        st=[x for x in strokes if len(x[0])]; super()._deposit(st,medium,strength)
        k=1. if len(st)<12 else .12
        for P,w,v in st:
            L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))] if len(P)>1 else np.zeros(1); ww=int(np.max(w))+6
            x0,y0=np.maximum(P.min(0)-ww,0).astype(int); x1,y1=np.minimum(P.max(0)+ww+1,[s.W,s.H]).astype(int)
            if x1>x0 and y1>y0:
                b=np.full((y1-y0,x1-x0),1e9,'f4'); n=max(1,len(P)//40)
                for i in range(len(P)-1,-1,-n):
                    j=max(0,i-n); cv2.line(b,tuple(int(a) for a in P[i]-[x0,y0]),tuple(int(a) for a in P[j]-[x0,y0]),float(s.T+L[j]*k/s.sp),ww)
                r=s.tm[y0:y1,x0:x1]; np.minimum(r,b,out=r)
            s.T+=L[-1]*k/s.sp
    def out(s,n):
        im=np.asarray(s.composite()).astype('f4')/255; r=np.clip(im/s.base,0,1.05)
        t=s.tm.copy(); ok=t<1e8; M=t[ok].max() if ok.any() else 1
        t=np.where(ok,t/M,1); cv2.imwrite(f'des/{n}.png',(np.clip(r,0,1)[...,::-1]*255).round().astype('u1')); np.save(f'des/{n}.npy',(t*255).astype('u1')); print(n,s.W,s.H,round(M),flush=True)
def ship(c,P0,P1,R,fins=True,rings=15,gores=6,shade=True,w=2.6,hatch=.72,side=1,search=1,sp=5.2):
    """P0 nariz, P1 cauda, R raio máximo"""
    P0,P1=np.array(P0,float),np.array(P1,float); D=P1-P0; L=np.hypot(*D); d=D/L; nv=np.array([-d[1],d[0]])*side
    u=np.r_[np.linspace(0,.06,10)**1,np.linspace(.075,1,40)]
    prof=lambda u:np.interp(u,[0,.008,.03,.07,.13,.22,.34,.5,.62,.74,.85,.94,1],[0,.17,.38,.58,.77,.93,1,1,.96,.83,.6,.3,.03])
    from scipy.interpolate import PchipInterpolator as PC
    pf=PC([0,.008,.03,.07,.13,.22,.34,.5,.62,.74,.85,.94,1],[0,.17,.38,.58,.77,.93,1,1,.96,.83,.6,.3,.03])
    at=lambda u,v:P0+np.outer(np.atleast_1d(u),D)+np.outer(np.atleast_1d(v*pf(np.atleast_1d(u)))*R,nv)
    f1=[(.80,.72),(.86,1.25),(.925,1.55),(.975,1.5),(.985,.9),(.97,.12)]
    def fin(sg): return np.array([P0+D*a+nv*R*b*sg for a,b in f1])
    if fins:
        for sg in(1,-1): c.contour(fin(sg),w*.9,.95,searching=search)
    c.contour(at(u,np.ones(len(u))),w,1,searching=search); c.contour(at(u,-np.ones(len(u))),w,1,searching=search)
    for g in np.linspace(-1,1,gores+2)[1:-1]: c.quill(at(u[3:],np.full(len(u)-3,np.sin(g*np.pi/2*.97))),w*.45,.55)
    for a in np.linspace(.07,.93,rings):
        v=np.linspace(-1,1,13); c.quill(at(a,0)+np.outer(v*pf(a)*R,nv)+np.outer(np.sqrt(1-v**2)*pf(a)*R*.13,-d),w*.42,.5)
    if fins: c.quills([at(np.linspace(.8,.98,6),np.zeros(6)+k) for k in(.06,-.06)],w*.7,.9)
    if shade:
        m=c.poly_mask(np.r_[at(u,np.ones(len(u))),at(u,-np.ones(len(u)))[::-1]]); yy,xx=c._grid(); q=(xx-P0[0])*nv[0]+(yy-P0[1])*nv[1]; q0=(xx-P0[0])*d[0]+(yy-P0[1])*d[1]
        V=q/(np.interp(q0/L,np.linspace(0,1,200),pf(np.linspace(0,1,200)))*R+1)
        c.hatch(m,np.clip(.42+.55*V,0,1)*hatch/.72,55,sp,levels=(.45,.66),cross=.86,width=w*.42,ink=.62)
        if fins:
            for sg,k in((1,.8),(-1,.4)): c.hatch(c.poly_mask(fin(sg)),k,55,sp,levels=(.3,.6),cross=None,width=w*.42,ink=.62)
    return at
