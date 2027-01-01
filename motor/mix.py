import json,numpy as np,librosa,soundfile as sf,os,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; J=json.load(open('cues.json')); M=J['mark']; D=J['dur']+.0; N=int(D*SR)+SR; rng=np.random.default_rng(5)
SFX='/home/user/canaldehistoria/.claude/skills/media-use/audio/assets/sfx/'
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
B={k:np.zeros((2,N)) for k in('sfx','amb','mus')}
def put(x,t,db=0,bus='sfx',pan=0):
  x=np.stack([x,x]) if x.ndim==1 else x; i=int(t*SR); 
  if i<0: x=x[:,-i:]; i=0
  n=min(x.shape[1],N-i); g=10**(db/20)
  if n>0: B[bus][0,i:i+n]+=x[0,:n]*g*(1-max(0,pan)); B[bus][1,i:i+n]+=x[1,:n]*g*(1+min(0,pan))
nm=lambda x: x/np.abs(x).max()
# --- sintetizados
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
F=lambda n: ld(SFX+n+'.mp3'); imp=[ld(f'snd/{x}.mp3') for x in(177242,259300,559529)]
def al(x):  # alinha no transiente
  m=np.abs(x).max(0); i=np.argmax(m>.45*m.max()); return x[:,max(0,i-int(.012*SR)):]/m.max()
V={}
for c in J['cues']:
  n,t,v=c['n'],c['t'],c['v']; r=n.rstrip('0123456789')
  if n in('tick0','tick1','tick2'): put(tick(1500+300*int(n[-1])),t,-13); put(sub(.9,90,46),t,-15); put(whoosh(.5,500,5000),t-.3,-19)
  elif n=='hit': put(al(imp[2]),t,-8)
  elif n=='burn': put(fire(3.2)*np.minimum(1,T(3.2)/.5)*np.minimum(1,(3.2-T(3.2))/.8),t,-11); put(whoosh(1.2,120,2200,.3),t-.1,-9)
  elif r=='whoosh': put(whoosh(1.0 if n=='whoosh' else .75,250,4200),t-.45,-12)
  elif n=='bloomhit': put(al(imp[2]),t,-6); put(shim(),t+.05,-25)
  elif n=='sub': put(sub(),t,-9)
  elif n=='riserS': put(whoosh(2.2,300,3000,.85),t,-19)
  elif n=='ping': put(shim((76,83)),t,-20); put(sub(1.2),t,-15)
  elif r=='piano': put(piano([64,67,71,74,76,83][int(n[-1])]),t,-17,pan=(int(n[-1])-2.5)*.1)
  elif n=='match': put(bp(ns(.5),1200,9000)*np.exp(-T(.5)*9)*.5,t,-15); put(fire(1.6)*np.exp(-T(1.6)*2),t,-22)
  elif n=='riser': x=F('riser'); p=np.argmax(np.abs(x).max(0))/SR; e=[q['t'] for q in J['cues'] if q['n']=='boom'][0]; put(x/np.abs(x).max(),e-p,-22)
  elif n=='cell': k=int(round((v-.4)/.03)); put(np.sin(2*np.pi*(82+k*9)*T(.5))*np.exp(-T(.5)*9)*np.minimum(1,T(.5)*200),t,-17+v*3); put(tick(900+110*k),t,-27)
  elif n in('boom','boom2'): put(al(imp[0]),t,-7 if n=='boom' else -11); put(sub(),t,-9)
  elif n=='pop': put(al(F('pop')),t,-18)
  elif n=='shimmer': put(shim(),t,-22)
  elif n=='slam': put(al(imp[2]),t,-4); put(al(F('impact-bass-1')),t,-9)
  elif n=='roll': put(tick(1100),t,-20)
  elif r=='thunder': put(thunder(),t,-8 if n=='thunder0' else -11,pan=[-.4,.35,0][int(n[-1])])
  elif n=='rainOn': V['r0']=t
  elif n=='rainOff': V['r1']=t
  elif n=='rope': put(whoosh(.9,200,1800,.7),t,-15); put(sub(.5,110,60),t+.78,-12)
  elif n=='tock': put(tock(),t,-17+6*(v-.7))
  elif r=='zap': put(zap(1. if n=='zap' else .7),t,-7 if n=='zap' else -10)
  elif n=='heart': put(heartb(),t,-7)
  elif n=='explode': put(al(imp[1]),t,-1.5); put(sub(3,95,28),t,-4); put(whoosh(1.1,90,3000,.25),t-.05,-5)
  elif n=='fireOn': V['f0']=t
  elif n=='morrison': V['m']=t
  elif n in('swell','swell2'): put(pad((40,52,59,64),5.5,2.2,2.2,900),t,-19)
  elif r=='hope': put(shim((76,79,83,88)),t,-21); put(sub(1.6,60,41),t,-14)
  elif n=='fireN': e=[q['t'] for q in J['cues'] if q['n']=='splash'][0]; d=e-t+.25; x=fire(d); put(x*np.minimum(1,T(d)/1.)[:x.shape[1]]*np.minimum(1,(d-T(d))/.25)[:x.shape[1]],t,-7)
  elif n=='splash': put(splash(),t,-4); put(al(imp[2]),t,-8)
  elif n=='run': put(whoosh(1.8,400,4500,.6),t,-16)
  elif n=='crackle': [put(zap(.35),t+.28*i,-19) for i in range(4)]
  elif n=='revhit': x=al(imp[2])[:,::-1]; x=x[:,-int(1.6*SR):]; put(x/np.abs(x).max(),D-x.shape[1]/SR,-13)
d=V['r1']-V['r0']+.12; x=rain(d); put(x*np.minimum(1,T(d)/.5)[:x.shape[1]]*np.minimum(1,(d-T(d))/.1)[:x.shape[1]],V['r0'],-7,'amb')
d=M['tM']-V['f0']; x=fire(d); e=np.interp(T(d),[0,.3,M['tL']-V['f0'],M['tL']-V['f0']+.8,d],[0,1,.85,.4,0])[:x.shape[1]]; put(x*e,V['f0'],-6,'amb')
# música
def mus(f,t0,t1,db,off=0,fi=1.5,fo=1.5,loop=True,hp=70):
  x=ld(f); x=x[:,int(off*SR):]; x=x/np.sqrt((x**2).mean())*.09; n=int((t1-t0)*SR)
  if loop and x.shape[1]<n:
    c=int(1.5*SR); o=x
    while o.shape[1]<n: w=np.linspace(0,1,c); o=np.concatenate([o[:,:-c],o[:,-c:]*np.sqrt(1-w)+x[:,:c]*np.sqrt(w),x[:,c:]],1)
    x=o
  x=x[:,:n].copy(); n=x.shape[1]; t=np.arange(n)/SR; x*=np.minimum(1,t/fi)*np.minimum(1,(t1-t0-t).clip(0)/fo); put(bp(x,hp),t0,db,'mus')
cu={c['n']:c['t'] for c in J['cues']}; cells=[c['t'] for c in J['cues'] if c['n']=='cell'][0]
mus('snd/Unsolved-Investigation-isaiah658_0.ogg',0,cells+1.2,-1,fi=.05,fo=1.8)
mus('snd/610534.mp3',cells-.6,cu['rainOff'],-3,off=8,fi=2.5,fo=.12)
mus('snd/610534.mp3',M['cut'],M['tM']+1.0,-2.5,off=42,fi=.4,fo=2)
mus('snd/Hope.mp3',M['tM']+.2,D,-.5,off=0,fi=1.5,fo=1.2)
# voz
v,_=librosa.load('voice.wav',sr=SR); v=np.pad(v,(0,max(0,N-len(v))))[:N]; v=bp(v,75); v=v+.22*bp(v,2800,7500)+.10*bp(v,90,220)
env=np.sqrt(bp(v**2,None,18).clip(0)); g=np.minimum(1,(.14/np.maximum(env,1e-4))**.45); g=np.where(env<.004,1,g); v=v*g; v=v/np.sqrt((v[np.abs(v)>.01]**2).mean())*.15
vr=fftconvolve(v,ir[0])[:N]*.045; vr2=fftconvolve(v,ir[1])[:N]*.045; V2=np.stack([v+vr,v+vr2])
if os.path.exists('morrison.wav'):
  mo,_=librosa.load('morrison.wav',sr=SR); mo=mo/np.sqrt((mo**2).mean())*.13; V2[:, int(V['m']*SR):int(V['m']*SR)+len(mo)]+=mo; act=v.copy(); act[int(V['m']*SR):int(V['m']*SR)+len(mo)]+=mo
else: act=v
e=np.sqrt(bp(act**2,None,4).clip(0)); duck=1/(1+(e/.05)**1.2); dk=lambda a: 1-a*(1-duck)
bg=B['mus']*dk(.62)*.95+B['sfx']*dk(.42)*.62+B['amb']*dk(.5)*.62; db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for k,l in json.load(open('timing.json')).items():
  if isinstance(l,dict): i,j=int(l['s']*SR),int(l['e']*SR); print(k,'voz-fundo %.1f dB'%(db(V2[:,i:j])-db(bg[:,i:j])),end=' | ')
print()
mix=V2+B['mus']*dk(.62)*.95+B['sfx']*dk(.42)*.62+B['amb']*dk(.5)*.62
mix=mix[:,:int(D*SR)]; sf.write('mix_raw.wav',mix.T/max(1,np.abs(mix).max()),SR)
from scipy.ndimage import maximum_filter1d,uniform_filter1d
def lufs(x):
  sf.write('tmp.wav',x.T,SR,subtype='FLOAT'); o=subprocess.run('ffmpeg -nostats -hide_banner -i tmp.wav -af ebur128=framelog=quiet -f null -',shell=True,capture_output=True,text=True).stderr; return float(o.split(' I:')[1].split('LUFS')[0])
def lim(x,c=.84):
  pk=maximum_filter1d(np.abs(x).max(0),int(.006*SR)); g=np.minimum(1,c/np.maximum(pk,1e-9)); k=int(.006*SR); g=-maximum_filter1d(-g,int(.03*SR)); return x*uniform_filter1d(g,k)
y=mix.copy()
for _ in range(3): y=mix*10**((-14-lufs(lim(y)))/20)*(np.abs(y).max()/np.abs(mix).max())
sf.write('mix.wav',lim(y).T,SR,subtype='PCM_24')
for k,b in [('voz',V2),*B.items()]: print(k,round(20*np.log10(np.sqrt((b**2).mean())+1e-9),1))
