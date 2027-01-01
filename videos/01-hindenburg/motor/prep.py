import sys; sys.path.insert(0,'../../../.claude/skills/claude-drawing-skill/lib')
import numpy as np,cv2
from codex import Codex
c=Codex(2160,2160,seed=11); c.sheet(margin=(-60,-60),lost_corner=None,stains=[(420,500,260),(1700,1500,330)],foxing=.7,edges=0,age=1); c.show_through(300,1500,700,lines=9,size=34,strength=.035); c.show_through(1250,350,620,lines=7,size=34,strength=.03)
p=np.asarray(c.composite()).astype('f4'); # torna emendável
def seam(p,ax,n=240):
    w=np.linspace(0,1,n); w=w*w*(3-2*w); w=w[:,None,None] if ax==0 else w[None,:,None]
    a=p.take(range(n),ax); b=p.take(range(p.shape[ax]-n,p.shape[ax]),ax); r=b*(1-w)+a*w
    return np.concatenate([r,p.take(range(n,p.shape[ax]-n),ax)],ax)
p=seam(seam(p,0),1); cv2.imwrite('des/papel.png',p[...,::-1]); print(p.shape)
def noise(S,base,oct,seed):  # ruído periódico
    r=np.random.default_rng(seed); o=np.zeros((S,S),'f4'); a=1
    for k in range(oct):
        n=base*2**k; g=r.random((n,n)).astype('f4'); g=np.pad(g,2,mode='wrap'); q=cv2.resize(g,None,fx=S/n,fy=S/n,interpolation=cv2.INTER_CUBIC); m=int(round(2*S/n)); o+=a*q[m:m+S,m:m+S]; a*=.5
    o-=o.min(); return o/o.max()
np.save('des/n1.npy',noise(1024,4,7,1)); np.save('des/n2.npy',noise(1024,8,6,2)); np.save('des/n3.npy',noise(1024,16,5,3))
