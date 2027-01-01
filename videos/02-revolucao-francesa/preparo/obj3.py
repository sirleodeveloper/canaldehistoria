import cv2,numpy as np
v=cv2.imread('arte/versalhes.png').astype('f4'); h,w=v.shape[:2]; print(v.shape); r=np.random.default_rng(2)
y0,y1=int(.065*h),int(.735*h); m=v[y0:y1]; sk=cv2.GaussianBlur(m[10:40].mean(0,keepdims=True),(0,0),120); S=420; g=np.linspace(0,1,S)[:,None,None]; sky=sk*(1-.30*(1-g)*np.array([.55,.85,1.])); 
# chão: última faixa esticada em perspectiva, com textura de areia
B=620; fa=m[-26:-2]; gr=cv2.resize(cv2.GaussianBlur(fa,(0,0),6),(w,B),interpolation=cv2.INTER_CUBIC); gr=cv2.GaussianBlur(gr,(0,0),25); n=cv2.resize(r.random((90,w//26)).astype('f4'),(w,B),interpolation=cv2.INTER_CUBIC)*.5+cv2.resize(r.random((240,w//7)).astype('f4'),(w,B))*.5; gr=gr*(1+(.20*(n-.5))[...,None])*(1-.30*np.linspace(0,1,B)[:,None,None]**1.5)
C=np.vstack([sky,m,gr]); k=46
for c,l in((S,k),(S+len(m),k)): a=cv2.GaussianBlur(C[c-2*l:c+2*l],(0,0),14); q=np.exp(-(np.arange(-2*l,2*l)/(l*.7))**2)[:,None,None]; C[c-2*l:c+2*l]=C[c-2*l:c+2*l]*(1-q)+a*q
cv2.imwrite('arte/jardim.png',C.clip(0,255).astype('u1')); k=1400/w; np.save('arte/jardim_d.npy',np.zeros((int(len(C)*k),1400),'f2')); print(C.shape); cv2.imwrite('gr.jpg',cv2.resize(C.clip(0,255).astype('u1'),None,fx=.28,fy=.28,interpolation=3))
c='/home/user/canaldehistoria/videos/02-revolucao-francesa/cenas.py'; s=open(c).read()
def R(a,b):
    global s; assert a in s,a; s=s.replace(a,b)
R("Pintura('versalhes',t_ver)","Pintura('jardim',t_ver)"); H=C.shape[0]; R("(tV,(3050,900,1.16,-30)),(tP,(3560,880,1.20,10)),(tQ+1.2,(4050,900,1.26,30))",f"(tV,(3050,{H//2},1.20,-30)),(tP,(3560,{H//2+20},1.24,10)),(tQ+1.2,(4050,{H//2+10},1.30,30))")
R("930+(1-q)*900","560+(1-q)*900"); R("*np.array([.42,.44,.52])","*np.array([.50,.52,.60])")
a="            moeda(F,x,y,d,g,t,rot"; b="            if t>tV: moedinhas(F,t,46,tP,p('a','povo')+.3,True,(x,y),9)\n"; R(b,""); R(a,b+a)
R("F=F*(np.array([1.15,.82,.62])*(1-am)+np.array([.86,1.08,1.42])*am)*(.80+.55*am)","F=F*(np.array([.72,.66,.60])*(1-am)+np.array([1.02,1.36,1.72])*am)")
R("brilho(F,X,Y,560,(.03,.17,.42),(.85-.5*am)*(.85+.15*math.sin(t*12+j*2)))","F*=1+up(np.exp(-((HX-X)**2+(HY-Y-120)**2)/(2*520**2)))[...,None]*np.array([-.25,.55,1.5])*(1-.6*am)*(.88+.12*math.sin(t*12+j*2))")
R("F*np.array([.92,1.,1.08])*1.06","F*np.array([1.0,1.03,1.04])")
open(c,'w').write(s)
