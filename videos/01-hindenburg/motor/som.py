import json,re,os,sys; os.chdir(os.path.dirname(os.path.abspath(__file__)))
src=open('mixold.py').read(); a=src.index('B={k:'); b=src.index('F=lambda n:')
import numpy as np,librosa,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
T_=json.load(open('timing.json')); SR=48000; D=T_['dur']; N=int(D*SR)+SR; rng=np.random.default_rng(5)
exec(src[src.index('def ld('):b])
m=src.index('def mus('); exec(src[m:src.index("cu={c['n']",m)].replace("x=ld(f)","x=ld('../'+f)"))
from scipy.ndimage import maximum_filter1d,uniform_filter1d
l0=src.index('def lufs('); exec(src[l0:src.index('y=mix.copy()')])
import cenas as C
from film import w_,s_,e_
S=lambda n:(lambda x:x/np.abs(x).max())(ld(f'sfx/{n}.wav'))
I=[ld(f'../snd/{x}.mp3') for x in(177242,259300,559529)]
def al(x): m=np.abs(x).max(0); i=np.argmax(m>.45*m.max()); return x[:,max(0,i-int(.012*SR)):]/m.max()
def pena(t0,d,db,pan=0):
    p=S('pen'); n=int(d*SR); off=rng.integers(0,int(.4*SR)); x=np.tile(p,(1,int(n/p.shape[1])+2))[:,off:off+n]; t=np.arange(n)/SR; x=bp(x,500,9000)*np.minimum(1,t/.06)*np.minimum(1,(d-t)/.25); put(x,t0,db,pan=pan)
# --- desenho
pena(0,2.3,-17); put(sub(1.6,70,38),0.02,-13)
for i in range(3): pena(w_('a','três')-.1+i*.45,.42,-15,.35); put(tock(),w_('a','três')-.05+i*.45,-24,pan=.3)
put(S('fwh'),C.tB-.1,-15); d=e_('b')-C.tB+.3; x=fire(d); t=T(d); put(x*np.minimum(1,t/.3)*np.minimum(1,(d-t)/.7),C.tB,-15); pena(w_('b','trinta'),.7,-19)
put(S('wlo'),C.tC0-.3,-12); put(whoosh(1.5,200,3200,.6),C.tC0-.1,-17); pena(C.tC0+.2,1.3,-22)
put(sub(2.6,62,36),w_('c','hindenburg')-.1,-10); put(shim((64,71,76,80)),w_('c','hindenburg')-.05,-25); pena(w_('c','hindenburg')-.1,.9,-19)
d=C.tD1-C.tC0+.8; t=T(d); mo=sum(np.sin(2*np.pi*f*t+i)*g for i,(f,g) in enumerate(((58,1),(87,.6),(116.4,.5),(174,.25))))*(1+.25*np.sin(2*np.pi*11*t)); z=bp(mo*.2+.25*bp(ns(d),60,260),45,420); e=np.minimum(1,t/1.5)*np.minimum(1,(d-t)/.9); put(nm(z)*e,C.tC0+.2,-25); w=bp(ns(d),250,1800)*.1*(1+.5*np.sin(t*.9)); put(w*e,C.tC0+.2,-16)
put(whoosh(1.4,200,3000,.55),C.tD0-.1,-18)
for k,wd in enumerate(('cabines','restaurante','piano')): q=w_('d',wd)-.25; pena(q,1.0,-17,(-.2,.1,.2)[k])
for i,n in enumerate((64,67,71,76)): put(piano(n),w_('d','piano')+.02+i*.13,-15-i*.5,pan=-.2+.15*i)
put(whoosh(1.5,160,2600,.55),C.tE0,-16); put(S('wlo'),C.tE0-.2,-15)
put(whoosh(1.5,500,6000,.8),w_('e','escondia')+.1,-23); put(sub(2.4,58,33),w_('e','problema'),-10)
q0=w_('e','duzentos'); q1=w_('e','hidrogênio')+.25
for k in range(16): tt=q0+(k/17)*(q1-q0); put(np.sin(2*np.pi*(70+k*7)*T(.5))*np.exp(-T(.5)*9)*np.minimum(1,T(.5)*200),tt,-17+k*.25)
put(sub(2.4,66,33),w_('e','hidrogênio'),-8); put(zap(.7),w_('e','faísca'),-12)
# --- tempestade
put(S('wlo'),C.tF-.2,-9); put(S('tcr'),s_('f')+1.35,-12,pan=-.3); put(S('trl'),w_('f','tempestade')-.1,-10,pan=.3)
d=C.tG-C.tF+.1; t=T(d); x=rain(d); fim=w_('g','então')-C.tF; put(x*np.minimum(1,t/1.5)*np.interp(t,[0,fim-.3,fim+.1,d],[1,1,.12,.05]),C.tF,-7,'amb')
g=w_('g','então'); put(zap(.5),g+.05,-15); put(zap(.9),C.tG-.55,-9); put(heartb(),g+.1,-9)
# --- fogo
put(al(I[1]),C.tG,-2); put(sub(3.4,92,27),C.tG,-4); put(S('fwh'),C.tG-.1,-6); put(S('exn'),C.tG,-9)
d=C.tI-C.tG+1.2; x=fire(d); t=T(d); put(x*np.minimum(1,t/.3)*np.interp(t,[0,C.tH-C.tG,C.tE2-C.tG+.9,d],[1,.55,.2,0]),C.tG,-6,'amb')
put(al(I[0]),C.tG+1.5,-11); put(whoosh(1.5,90,2000,.5),C.tE2-.1,-14); put(al(I[2]),C.tH+.35,-9); put(sub(2.6,60,30),C.tH+.3,-7)
# --- papel de novo
put(S('page'),C.tI+.1,-16); pena(s_('i'),2.2,-20); 
for i in range(0,97,4): put(tick(1000+rng.integers(0,500)),s_('i')+.05+i/97*1.9,-31,pan=rng.uniform(-.4,.4))
put(shim((64,71,76,83)),w_('i','sessenta')+.1,-20); put(sub(2.2,60,41),w_('i','sessenta'),-14)
put(whoosh(1.4,200,2600,.55),C.tJ0-.1,-18); pena(C.tJ0+.35,1.7,-19); pena(w_('j','eletricidade'),.7,-20)
put(al(zap(.6)),C.SPK,-7); put(sub(1.2,90,45),C.SPK,-13)
put(whoosh(1.7,160,2600,.55),C.tK0-.1,-17); pena(C.tK0+.3,1.3,-23); put(shim((64,68,71,76)),e_('k')+.1,-21); put(sub(2.6,58,36),e_('k')+.05,-13)
# --- música
mus('snd/Unsolved-Investigation-isaiah658_0.ogg',0,C.tE0+1.4,-1,fi=.05,fo=1.8)
mus('snd/610534.mp3',C.tE0-.2,g+.15,-2.5,off=8,fi=2.,fo=.25)
mus('snd/610534.mp3',C.tG,C.tI+1.4,-2.5,off=42,fi=.3,fo=2)
mus('snd/Hope.mp3',C.tI+.1,D,-.5,off=0,fi=1.6,fo=1.6)
# --- voz
v,_=librosa.load('voz/narracao.wav',sr=SR); v=np.pad(v,(0,max(0,N-len(v))))[:N]
env=np.sqrt(bp(v**2,None,18).clip(0)); g_=np.minimum(1,(.14/np.maximum(env,1e-4))**.35); v=v*np.where(env<.004,1,g_); v=v/np.sqrt((v[np.abs(v)>.01]**2).mean())*.15
V2=np.stack([v+fftconvolve(v,ir[i])[:N]*.016 for i in(0,1)])
e=np.sqrt(bp(v**2,None,4).clip(0)); duck=1/(1+(e/.05)**1.2); dk=lambda a:1-a*(1-duck)
bg=B['mus']*dk(.62)*.9+B['sfx']*dk(.45)*.62+B['amb']*dk(.55)*.6; db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
for k,l in T_.items():
    if isinstance(l,dict): i,j=int(l['s']*SR),int(l['e']*SR); print(k,'voz-fundo %.1f'%(db(V2[:,i:j])-db(bg[:,i:j])),end=' | ')
mix=(V2+bg)[:,:int(D*SR)]; mix[:,-int(.35*SR):]*=np.linspace(1,0,int(.35*SR)); y=mix.copy()
gd=1.
for _ in range(4): gd*=10**((-14-lufs(lim(mix*gd)))/20)
y=lim(mix*gd); sf.write('mix.wav',y.T,SR,subtype='PCM_24'); print('\nLUFS',lufs(y),'pico',20*np.log10(np.abs(y).max()))
