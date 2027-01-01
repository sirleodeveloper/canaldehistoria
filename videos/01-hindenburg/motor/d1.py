from tc import *
import sys
def jumbo(c,cx,cy,L):
    k=L/70.7; p=lambda x,y:(cx+x*k,cy+(y-35.35)*k)
    for s in(1,-1):
        c.sanguine([p(0,0),p(s*1.6,1.5),p(s*2.9,5),p(s*3.25,10),p(s*3.25,22)],3,.95)
        c.sanguine([p(s*3.25,40),p(s*3.2,52),p(s*2.2,63),p(s*.5,70.7)],3,.95)
        c.sanguine([p(s*3.2,21),p(s*30,43),p(s*32,48),p(s*30.5,48),p(s*12,40),p(s*3.3,40)],3,.95)
        c.sanguine([p(s*2.3,61),p(s*10.5,68),p(s*11,70.5),p(s*1,68.6)],2.8,.95)
        for x,y in((11.7,27),(20.8,35)): c.sanguine([p(s*(x-1.2),y+2),p(s*(x-1.2),y-3.5),p(s*(x+1.2),y-3.5),p(s*(x+1.2),y+2)],2.5,.9)
        c.hatch(c.poly_mask([p(s*3.2,21),p(s*30,43),p(s*32,48),p(s*12,40),p(s*3.3,40)]),.55,55,7,levels=(.3,),cross=None,width=1.8,ink=.55,medium='chalk')
    c.hatch(c.poly_mask([p(0,0),p(3.25,10),p(3.25,52),p(0,70),p(0,0)]),.6,55,6,levels=(.3,),cross=None,width=1.8,ink=.6,medium='chalk')
    c.sanguine([p(0,58),p(0,70)],2.5,.9)
def A():
    c=TC(1080,1920,3); ship(c,(430,200),(430,1700),126,w=3.2); c.out('navio')
    c=TC(1080,1920,4); c.sp=2
    for i in range(3): jumbo(c,800,200+217+i*433,433)
    c.out('jumbos')
    c=TC(1080,1920,5); c.ruled((215,200),(215,1700),2.2,.9)
    for y in(200,1700): c.ruled((190,y),(300,y),1.8,.8); s=1 if y==200 else -1; c.quill([(203,y+s*26),(215,y),(227,y+s*26)],2.2,1)
    c.out('cota')
def J():
    c=TC(1500,900,9); ship(c,(1400,330),(130,520),120,w=3,side=-1); c.out("navio2")
def sea(n,seed,amp,sp,dens):
    c=TC(2600,420,seed); c.sp=3; r=np.random.default_rng(seed)
    y=60
    while y<400:
        x=-40+r.uniform(0,80); k=(y-40)/360
        while x<2600:
            L=r.uniform(70,190)*(.6+k); t=np.linspace(0,1,9); a=amp*(.35+k)
            c.quill(np.c_[x+t*L,y-a*np.sin(t*np.pi)**1.5+a*.35*np.sin(t*2*np.pi)],1.3+1.6*k,.6+.35*k); 
            if r.random()<dens: c.quill(np.c_[x+L*(.45+t*.4),y-a*.35+a*.5*t**2],1+1*k,.55)
            x+=L*r.uniform(.95,1.5)
        y+=sp*(.55+k*1.1)
    c.out(n)
def cloud(n,seed,W,H):
    c=TC(W,H,seed); r=np.random.default_rng(seed); c.sp=2
    pts=[];N=9; bx=np.linspace(W*.1,W*.9,N); top=H*.72-H*.5*np.sin(np.linspace(.12,np.pi-.12,N))*r.uniform(.7,1.08,N)
    bumps=[(bx[i],top[i]+W*.05,W*.082*r.uniform(.85,1.3)) for i in range(N)]
    m=np.zeros((H,W),'f4')
    for x,y,q in bumps: cv2.circle(m,(int(x),int(y)),int(q),1,-1); cv2.rectangle(m,(int(x-q*.8),int(y)),(int(x+q*.8),int(H*.76)),1,-1)
    m[int(H*.76):]=0
    for i,(x,y,q) in enumerate(bumps):
        th=np.deg2rad(np.linspace(178+r.uniform(-15,20),352+r.uniform(-20,15),22)); P=np.c_[x+np.cos(th)*q,y+np.sin(th)*q]
        keep=[p[1]<H*.765 and all(np.hypot(*(p-np.array(b[:2])))>b[2]*.94 for j,b in enumerate(bumps) if j!=i) for p in P]; Q=P[np.array(keep)]
        if len(Q)>3: c.contour(Q,2.1,.8,searching=1,spread=1.5)
        for f in(.62,.36): a=np.deg2rad(np.linspace(215,300+r.uniform(0,30),9)); c.quill(np.c_[x+np.cos(a)*q*f,y+np.sin(a)*q*f],1.2,.5)
    for k in range(5): x0=r.uniform(.05,.45)*W; L=r.uniform(.25,.5)*W; c.quill([(x0,H*(.76+.035*k)),(x0+L/2,H*(.765+.035*k)),(x0+L,H*(.758+.035*k))],1.3,.5)
    yy=c._grid()[0]; c.hatch(m,np.clip((yy/H-.35)*1.6,0,1)*.8,20,7,levels=(.3,.5),cross=None,width=1.1,ink=.42,length=(26,60)); c.out(n)
if __name__=='__main__':
    for a in sys.argv[1:]: eval(a)
