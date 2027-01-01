"""Som do canal: sintetizadores, colocação no tempo, música e mixagem a -14 LUFS.
Uso (som.py do vídeo): from som import *; comeca(duracao); put(som,tempo,dB); mus(arquivo,ini,fim,dB); mistura()"""
import os,json,subprocess,numpy as np,librosa,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000; N=0; D=0; B={}; rng=np.random.default_rng(5); AQ=os.path.dirname(os.path.abspath(__file__))
def comeca(d):
    global N,D; D=d; N=int(d*SR)+SR; B.update({k:np.zeros((2,N)) for k in('sfx','amb','mus')})
def ld(f,**k): y,_=librosa.load(f,sr=SR,mono=False,**k); return np.atleast_2d(y) if y.ndim>1 else np.stack([y,y])
def bp(x,lo=None,hi=None,o=2):
  if lo: x=sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x)
  if hi: x=sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x)
  return x
T=lambda d: np.arange(int(d*SR))/SR
ns=lambda d: rng.standard_normal(int(d*SR))
ir=np.stack([ns(2.6)*np.exp(-T(2.6)*2.3) for _ in 'LR']); ir=bp(ir,180,6500); ir/=np.sqrt((ir**2).sum(1))[:,None]
def rev(x,w=.35):
  x=np.stack([x,x]) if x.ndim==1 else x; p=np.pad(x,((0,0),(0,ir.shape[1]))); return p+w*np.stack([fftconvolve(x[i],ir[i])[:p.shape[1]] if 1 else 0 for i in(0,1)])[:, :p.shape[1]] if False else p+w*np.stack([np.pad(fftconvolve(x[i],ir[i]),(0,1))[:p.shape[1]] for i in (0,1)])
def put(x,t,db=0,bus='sfx',pan=0):
  x=np.stack([x,x]) if x.ndim==1 else x; i=int(t*SR); 
  if i<0: x=x[:,-i:]; i=0
  n=min(x.shape[1],N-i); g=10**(db/20)
  if n>0: B[bus][0,i:i+n]+=x[0,:n]*g*(1-max(0,pan)); B[bus][1,i:i+n]+=x[1,:n]*g*(1+min(0,pan))
nm=lambda x: x/np.abs(x).max()
def sub(d=2.2,f0=70,f1=34): t=T(d); return nm(np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t*7))/SR)*np.exp(-t*2.1)*np.minimum(1,t*400)+.25*np.tanh(3*np.sin(2*np.pi*np.cumsum(2*f1+f0*np.exp(-t*9))/SR))*np.exp(-t*4))
def tick(f=2200): t=T(.09); return rev(nm(np.sin(2*np.pi*f*t)*np.exp(-t*70)+.5*ns(.09)*np.exp(-t*220)),.12)
def tock(): t=T(.12); return rev(nm(np.sin(2*np.pi*780*t)*np.exp(-t*60)+.7*bp(ns(.12),1500)*np.exp(-t*160)),.15)
def zap(d=.9):
  t=T(d); c=np.zeros_like(t)
  for _ in range(46): i=rng.integers(0,int(len(t)*.8)); n=int(SR*rng.uniform(.002,.012)); s=rng.standard_normal(n)*np.exp(-np.arange(n)/n*5); c[i:i+n]+=s[:len(c)-i]*rng.uniform(.3,1)
  bz=np.sign(np.sin(2*np.pi*118*t))*ns(d)*.35*np.exp(-t*5); return rev(nm(bp(c*np.exp(-t*2.6)+bz,900,13000)+.5*np.exp(-t*90)*ns(d)),.25)
def thunder(d=5): t=T(d); e=np.exp(-t*.9)*(.5+.5*np.abs(bp(ns(d),None,3)/.006).clip(0,1.3)); x=bp(ns(d),28,190)*e*6+bp(ns(d),200,2600)*np.exp(-t*7)*1.0; return rev(nm(x),.5)
def rain(d): return np.stack([bp(ns(d),900,9000)*.5+bp(ns(d),200,900)*.35 for _ in 'LR'])*.2
def fire(d):
  t=T(d); o=[]
  for _ in 'LR':
    b=bp(ns(d),40,420)*(1+.6*np.clip(bp(ns(d),None,5)/.01,-1,1)); h=bp(ns(d),500,5000)*.25; c=np.zeros(len(t))
    for _ in range(int(d*38)): i=rng.integers(0,len(t)-900); n=rng.integers(60,800); c[i:i+n]+=rng.standard_normal(n)*np.exp(-np.arange(n)/n*6)*rng.uniform(.1,1)**2
    o.append(b*1.6+h+bp(c,1200)*.5)
  return np.stack(o)*.4
def piano(m,d=3.2):
  f=440*2**((m-69)/12); t=T(d); x=sum(np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*t+k)*np.exp(-t*(1.1+.55*k))/k**1.5 for k in range(1,11)); x+=.1*bp(ns(d),300,2500)*np.exp(-t*60); return rev(nm(x*np.minimum(1,t*350)),.55)
def pad(ms,d,a=1.,r=1.5,br=1600):
  t=T(d); o=[]
  for s in(0,1):
    x=0
    for m in ms:
      f=440*2**((m-69)/12)
      for dt in(-.07,.05,.11): x=x+sum(np.sin(2*np.pi*f*2**(dt*(1-2*s)/12)*k*t+rng.uniform(0,6))/k**1.25 for k in range(1,9))
    o.append(bp(x,60,br))
  return nm(np.stack(o))*np.minimum(1,t/a)*np.minimum(1,(d-t)/r)
def shim(ms=(76,83,88,91)): return rev(nm(sum(np.pad(nm(np.sin(2*np.pi*440*2**((m-69)/12)*T(2))*np.exp(-T(2)*2.2)*np.minimum(1,T(2)*60)),(int(i*.07*SR),int((3-i)*.07*SR)))for i,m in enumerate(ms))),.8)
def whoosh(d=.9,lo=300,hi=3500,pk=.55):
  t=T(d); e=np.where(t<pk*d,(t/(pk*d))**2.4,np.exp(-(t-pk*d)*9)); n=ns(d); k=np.clip(e,0,1); return rev(np.stack([bp(n,lo,900)*(1-k)+bp(n,lo*1.5,hi)*k]*2)*e*.8,.25)
def heart(): x=np.zeros(int(.7*SR)); 
def heartb():
  x=np.zeros(int(.75*SR))
  for o,g in((0,1),(.19,.7)): s=nm(np.sin(2*np.pi*np.cumsum(44+45*np.exp(-T(.3)*26))/SR)*np.exp(-T(.3)*13)); i=int(o*SR); x[i:i+len(s)]+=s*g
  return x
def splash(d=2.4): t=T(d); return rev(np.stack([bp(ns(d),350,8000)*np.exp(-t*2.2)*np.minimum(1,t*60)+bp(ns(d),60,300)*np.exp(-t*5)*2.5 for _ in 'LR'])*.45,.5)
def al(x):  # alinha no transiente
  m=np.abs(x).max(0); i=np.argmax(m>.45*m.max()); return x[:,max(0,i-int(.012*SR)):]/m.max()
def mus(f,t0,t1,db,off=0,fi=1.5,fo=1.5,loop=True,hp=70):
  x=ld(f); x=x[:,int(off*SR):]; x=x/np.sqrt((x**2).mean())*.09; n=int((t1-t0)*SR)
  if loop and x.shape[1]<n:
    c=int(1.5*SR); o=x
    while o.shape[1]<n: w=np.linspace(0,1,c); o=np.concatenate([o[:,:-c],o[:,-c:]*np.sqrt(1-w)+x[:,:c]*np.sqrt(w),x[:,c:]],1)
    x=o
  x=x[:,:n].copy(); n=x.shape[1]; t=np.arange(n)/SR; x*=np.minimum(1,t/fi)*np.minimum(1,(t1-t0-t).clip(0)/fo); put(bp(x,hp),t0,db,'mus')
def lufs(x):
  sf.write('tmp.wav',x.T,SR,subtype='FLOAT'); o=subprocess.run('ffmpeg -nostats -hide_banner -i tmp.wav -af ebur128=framelog=quiet -f null -',shell=True,capture_output=True,text=True).stderr; return float(o.split(' I:')[1].split('LUFS')[0])
def lim(x,c=.84):
  pk=maximum_filter1d(np.abs(x).max(0),int(.006*SR)); g=np.minimum(1,c/np.maximum(pk,1e-9)); k=int(.006*SR); g=-maximum_filter1d(-g,int(.03*SR)); return x*uniform_filter1d(g,k)
S=lambda n:nm(ld(f'{AQ}/sfx/{n}.wav'))           # efeitos prontos do motor
def rec(f,a=0,d=None,ini=.01,fim=.15,hp=None,lp=None,vel=1.):
    """recorte de gravação: começa em a, dura d segundos; vel muda tom e velocidade"""
    x=ld(f,offset=a,duration=None if d is None else d*vel)
    if vel!=1: n=int(x.shape[1]/vel); x=np.stack([np.interp(np.arange(n)*vel,np.arange(x.shape[1]),c) for c in x])
    x=bp(x,hp,lp) if hp or lp else x; t=np.arange(x.shape[1])/SR; return nm(x)*np.minimum(1,t/ini)*np.minimum(1,(t[-1]-t)/fim)
def curva(x,ts,vs): return x*np.interp(np.arange(x.shape[1])/SR,ts,vs)
def mistura(voz='voz/narracao.wav',timing='timing.json',saida='mix.wav',sala=.016,abaixa=(.74,.52,.72)):
    v,_=librosa.load(voz,sr=SR); v=np.pad(v,(0,max(0,N-len(v))))[:N]; env=np.sqrt(bp(v**2,None,18).clip(0)); g=np.minimum(1,(.14/np.maximum(env,1e-4))**.35); v=v*np.where(env<.004,1,g); v=v/np.sqrt((v[np.abs(v)>.01]**2).mean())*.15
    V=np.stack([v+fftconvolve(v,ir[i])[:N]*sala for i in(0,1)]); e=np.sqrt(bp(v**2,None,4).clip(0)); duck=1/(1+(e/.05)**1.2); dk=lambda a:1-a*(1-duck)
    bg=B['mus']*dk(abaixa[0])*.9+B['sfx']*dk(abaixa[1])*.62+B['amb']*dk(abaixa[2])*.6; db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
    for k,l in json.load(open(timing)).items():
        if isinstance(l,dict): i,j=int(l['s']*SR),int(l['e']*SR); print(k,'voz-fundo %.1f'%(db(V[:,i:j])-db(bg[:,i:j])),end=' | ')
    ruim=[]                                        # palavras em que o fundo chega perto da voz
    for k,l in json.load(open(timing)).items():
        if isinstance(l,dict):
            for w in l['w']:
                i,j=int(w[1]*SR),int(max(w[2],w[1]+.12)*SR); q=db(bp(V[:,i:j],250,4500))-db(bp(bg[:,i:j],250,4500))
                if q<5: ruim.append(f'{w[0]} {q:.0f}')
    print('\npalavras apertadas:',ruim)
    m=(V+bg)[:,:int(D*SR)]; n=int(.35*SR); m[:,-n:]*=np.linspace(1,0,n); gd=1.
    for _ in range(4): gd*=10**((-14-lufs(lim(m*gd)))/20)
    y=lim(m*gd); sf.write(saida,y.T,SR,subtype='PCM_24'); os.path.exists('tmp.wav') and os.remove('tmp.wav'); print('\nLUFS',lufs(y),'pico %.1f'%(20*np.log10(np.abs(y).max()))); os.remove('tmp.wav')
