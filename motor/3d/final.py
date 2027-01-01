# fr/<cena> (720x1280, passo 1 ou 2) -> fz/<cena> (1080x1920, 30 q/s): fluxo óptico p/ quadros intermediários, estabilização temporal do ruído, nitidez e brilho
import cv2,numpy as np,sys,os,glob
cv2.setNumThreads(1); k=sys.argv[1]; R='/tmp/claude-0/s/777914388429/scratchpad/'; fs=sorted(int(os.path.basename(p)[:4]) for p in glob.glob(f'{R}fq/{k}/[0-9]*.jpg') if '.tmp.' not in p); os.makedirs(f'{R}fz/{k}',exist_ok=True)
a,z=(int(x) for x in sys.argv[2].split(':')) if len(sys.argv)>2 else (0,9999); S=set(fs); rd=lambda f:cv2.imread(f'{R}fq/{k}/{f:04d}.jpg'); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); g=lambda x:cv2.cvtColor(x,cv2.COLOR_BGR2GRAY); C={}
def im(f):
  if f not in C:
    if len(C)>5: C.pop(next(iter(C)))
    C[f]=rd(f)
  return C[f]
h,w=im(fs[0]).shape[:2]; gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); FL={}
def flow(p,q):
  if (p,q) not in FL:
    if len(FL)>8: FL.pop(next(iter(FL)))
    FL[p,q]=D.calc(g(im(p)),g(im(q)),None)
  return FL[p,q]
warp=lambda I,F,s:cv2.remap(I,gx+F[...,0]*s,gy+F[...,1]*s,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def mid(p,q,u):
  F,B=flow(p,q),flow(q,p); A=warp(im(p),(B*u),1).astype(np.float32); Z=warp(im(q),(F*(1-u)),1).astype(np.float32); e=cv2.GaussianBlur(np.abs(A-Z).mean(2),(0,0),2); m=np.clip((e-14)/30,0,1)[...,None]; L=im(p).astype(np.float32)*(1-u)+im(q)*u; return (A*(1-u)+Z*u)*(1-m)+np.maximum(L,(A*(1-u)+Z*u))*m
def est(f,d):
  c=im(f).astype(np.float32); W=np.ones((h,w,1),np.float32); o=c.copy()
  for q in(f-d,f+d):
    if q in S: x=warp(im(q),flow(f,q),1).astype(np.float32); e=cv2.GaussianBlur(np.abs(x-c).mean(2),(0,0),1.5)[...,None]; m=np.exp(-(e/5.)**2)*.8; o+=x*m; W+=m
  return o/W
def out(x,f):
  x=cv2.resize(np.clip(x,0,255),(1080,1920),interpolation=cv2.INTER_LANCZOS4); b=cv2.GaussianBlur(x,(0,0),1.3); x=x+(x-b)*.45; s=cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA); hi=np.clip(s-205,0,50)*2.2; hb=cv2.GaussianBlur(hi,(0,0),5)*.30+cv2.GaussianBlur(hi,(0,0),22)*.34; hb=cv2.resize(hb,(1080,1920),interpolation=cv2.INTER_LINEAR); x=255-(255-np.clip(x,0,255))*(1-np.clip(hb,0,255)/255); cv2.imwrite(f'{R}fz/{k}/{f:04d}.jpg',np.clip(x,0,255).astype(np.uint8),[1,95])
for f in range(max(a,fs[0]),min(z,fs[-1]+1)):
  if f in S: d=1 if f-1 in S or f+1 in S else 2; out(est(f,d),f)
  else:
    p=max(x for x in fs if x<f); q=min(x for x in fs if x>f); out(mid(p,q,(f-p)/(q-p)),f)
print('OK',k,fs[0],fs[-1])
