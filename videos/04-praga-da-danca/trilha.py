"""Trilha do vídeo 4: a dança e a música batem juntas; cada som é de uma coisa que se vê (modelo: vídeo 3)."""
import sys,os,json; os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'../../motor')
from som import *
M=json.load(open('marcas.json')); J=json.load(open('timing.json')); DUR=J['dur']; S0=M['S0']; comeca(DUR); r=np.random.default_rng(4); T1,T2,T3,T4,T5,T6,T7=(M[f'T{i}'] for i in range(1,8)); V2='../02-revolucao-francesa/'
F=lambda n:next(p for p in(f'snd/{n}.mp3',f'../03-mona-lisa/snd/{n}.mp3',V2+f'v2/snd/{n}.mp3',V2+f'snd/{n}.mp3') if os.path.exists(p))
def camada(f,ts,vs,db,a=0,vel=1.,pan=0,lp=9000,bus='amb'):
    d=ts[-1]-ts[0]; x=ld(F(f),offset=a,duration=(d+.2)*vel); i=np.arange(min(int(d*SR),int(x.shape[1]/vel))); x=np.stack([np.interp(i*vel,np.arange(x.shape[1]),c) for c in x]); x=bp(x,120,lp); x/=np.sqrt((x**2).mean())*6+1e-9; put(curva(x,np.array(ts)-ts[0],vs),ts[0],db,bus,pan)
folha=lambda t,db=-12,pan=0,v=1.: (put(al(rec(F(547980),4.3,.55,fim=.25,vel=v)),t,db,pan=pan),put(sub(.5,120,60),t,db-8))
passa=lambda t,db=-10,d=.9,pan=0: (put(whoosh(d,160,2600,.55),t-.5*d,db,pan=pan),put(rec(F(547980),0,d,ini=.15,fim=.3),t-.5*d,db-3,pan=pan))
rasgo=lambda t,d,db: (put(rec(F(547980),0,d,ini=.05,fim=.15,vel=1.25),t,db),put(curva(np.stack([bp(ns(d),1500,9000)*(.4+.6*np.abs(bp(ns(d),None,40)/.04).clip(0,1.5))]*2),[0,.05,d-.08,d],[0,.3,.3,0]),t,db-2))
madeira=lambda t,db,v=1.,lp=2600: put(al(rec(F(336888),1.0,.6,fim=.35,vel=v,lp=lp)),t,db)
lapis=lambda t,d,db,a=.5: put(rec(F(336381),a,d,ini=.02,fim=.06),t,db)
carimbo=lambda t,db: (put(al(rec(F(470710),.45,.6,fim=.25,vel=.85)),t,db),put(sub(.9,95,42),t,db-2),madeira(t,db-6,.9,1500))
# passos: recortes de passos gravados num saguão; tempos iguais aos do andar do homem (1,9 por segundo)
P0=(5.73,6.4,7.97,2.4); passo=lambda t,db,j,pan=0: put(al(rec(F(536290),P0[j%4]-.02,.42,ini=.005,fim=.2,lp=5200)),t,db,pan=pan)
# pés descalços na madeira: batidas separadas da gravação
_p=ld(F(273395)); _e=np.convolve((_p**2).mean(0),np.ones(480)/480,'same')[::240]; _t=[]
for k in np.argsort(-_e):
    if all(abs(k-q)>70 for q in _t) and 40<k<len(_e)-120: _t.append(k)
    if len(_t)==8: break
pe=lambda t,db,j=0,pan=0: (put(al(_p[:,_t[j%8]*240-2400:_t[j%8]*240+11000]*np.r_[np.ones(7000),np.linspace(1,0,6400)]),t-.012,db,pan=pan),put(sub(.28,120,62),t,db-9))
bat=lambda a,b:[x for x in np.r_[np.arange(.05,S0,.5),np.arange(S0,DUR,1/1.5)] if a<=x<b]
def cai(t,db=-6): put(sub(1.2,88,36),t,db); madeira(t,db-3,.72,1400); pe(t+.02,db-2,3); put(whoosh(.5,140,1500,.8),t-.42,db-6)
# ---- transições
for t,c,d in M['trans']: (rasgo(t,d,-9) if c=='f' else passa(t+d*.5,-10 if c=='p' else -7))
# 1 a mulher
put(whoosh(1.6,110,1500,.5),.1,-14); [pe(t,-13 if t>.6 else -9,j,.25*(-1)**j) for j,t in enumerate(bat(0,T2['ini']))]; folha(T1['mil']+.12,-10); put(sub(1.2,86,40),T1['mil']+.1,-8); put(whoosh(.5,160,2300,.6),T1['e']-.2,-10); folha(T1['e']+.1,-10); folha(T1['par']-.05,-11)
# 2 Estrasburgo: rio e pássaros; música risca e some; só os pés
camada(796519,[T2['ini'],T2['ini']+.5,T2['nao'],T2['nao']+.4],[0,1,1,0],-9,a=2); folha(T2['est']+.08,-12); folha(T2['jul']+.08,-11)
tx=T2['mus']+.12; [lapis(tx+.17*j,.17,-7,.6+j*.9) for j in(0,1)]; put(whoosh(.5,150,1800,.6),T2['nem']-.16,-9); folha(T2['nem']+.1,-10); [lapis(T2['fes']+.08+.17*j,.17,-7,2.4+j*.9) for j in(0,1)]; folha(T2['fes']+.05,-13)
[pe(t,-5,j,.3*(-1)**j) for j,t in enumerate(bat(T2['ela']+.25,T2['cai']))]; [put(whoosh(.42,180,2000,.5),T2['ela']+.25+.38*j,-15,pan=.4*(-1)**j) for j in range(4)]; folha(T2['dias'],-14)
cai(T2['cai']+.42,-4); put(whoosh(.9,110,1300,.8),T2['ac']-.35,-12); [pe(t,-11,j,.25*(-1)**j) for j,t in enumerate(bat(T2['dan'],T3['ini']))]; folha(16.65,-10)
# 3 a multidão brota
for i in range(14): t=T3['ini']+.30+i*.125; folha(t,-19+.25*i,r.uniform(-.7,.7),1.5) if i%2==0 else pe(t,-15,i,r.uniform(-.7,.7))
folha(T3['tri']-.17,-10); put(whoosh(1.5,110,2600,.75),T3['ag']-.35,-9); camada(384401,[T3['ag']-.5,T3['qua']+.2,T4['ini'],T4['ini']+.35],[0,1,.9,0],-12,a=8)
for j,t in enumerate(bat(T3['ini'],T4['ini'])): [pe(t+r.uniform(0,.03),-14+min(4,1.1*(t-T3['ini'])),j+q,(-.6,0,.6)[q]) for q in range(3)]
put(sub(1.6,82,34),T3['qua'],-6); folha(T3['qua']+.06,-10)
# 4 frasco, receita, salões, palco
camada(432350,[T4['san']-.2,T4['san']+.1,T4['que']+.3,T4['rec']],[0,1,.8,0],-7,a=1.5); put(whoosh(1.,110,1500,.6),T4['san']-.4,-13); folha(T4['que']+.02,-10)
put(al(rec(F(547980),4.3,.8,fim=.25,vel=.8)),T4['rec']+.1,-8); folha(T4['dan']+.05,-13); carimbo(T4['mais']+.06,-3); put(sub(2.,82,30),T4['mais']+.05,-4); carimbo(T4['mais']+.48,-8)
t=T4['sal']-.18; put(rec(F(573681),.1,.9,ini=.05,fim=.3,vel=.7),t,-7); madeira(t,-10,.7,1800); folha(T4['sal'],-14)
t=T4['mon']+.18; cai(t,-5); madeira(t+.12,-9,1.1); put(whoosh(.4,160,2000,.7),T4['pal']-.2,-12); pe(T4['pal']+.15,-7,2); folha(T4['pal']+.02,-13)
for t in(T4['con']-.05,T4['mus']-.38): put(whoosh(.4,160,2000,.6),t-.05,-12); madeira(t+.28,-11,1.2)
[pe(t,-11,j,.3*(-1)**j) for j,t in enumerate(bat(T4['pal']+.2,T5['ini']))]
for j,t in enumerate(bat(T4['mus'],S0)): put(nm(sub(.35,150,78)),t,-9); put(nm(sub(.25,170,95)),t+.25,-14)       # tambor do músico
# 5 só piorou: quedas
put(sub(2.6,70,26),T5['pio']+.08,-3); folha(T5['pio'],-9); [cai(t,d) for t,d in((T5['des']+.40,-8),(T5['des']+.73,-8),(T5['ex']-.12,-10),(T5['ex']+.26,-4))]
for t in bat(T5['fal']+.4,T5['fim']): [put(tock(),t+.09*q,-15-3*q,pan=.3-.6*(q%2)) for q in range(3)]                     # ossos
folha(T5['mor'],-11); folha(T5['nin']+.03,-10); put(sub(1.4,78,36),T5['nin'],-9)
# 6 altar, proibição, procissão, sapatos, fim
put(rec(F(573681),.1,1.,ini=.05,fim=.3,vel=.6),T6['cas']-.35,-9); madeira(T6['vito'],-12,.8,1500); put(shim((64,68,71,76)),T6['vito']-.1,-22); folha(T6['vito']+.05,-13)
t=T6['pro']+.05; carimbo(t,-2); put(sub(2.2,76,28),t,-4); folha(43.45,-12); lapis(43.6,.22,-8,4.)
sino=lambda t,db: put(rec(F(554655),.0,4.5,ini=.005,fim=2.5,lp=4200,vel=.8),t,db)
sino(T6['lev']+.25,-9); sino(T6['lev']+3.,-12); [pe(t,-12-2*(j>5),j,r.uniform(-.5,.5)) for j,t in enumerate(np.arange(T6['lev']+.2,T6['lev']+2.0,.17))]
for j in range(4): t=T6['sap']+.33+j*.13; pe(t,-3,j,.35*(-1)**j); madeira(t,-11,1.3)
[lapis(T6['ver']-.05+.07*j,.16,-13,1+j) for j in range(3)]; folha(T6['ver'],-12); [pe(t,-7,j,.35*(-1)**j) for j,t in enumerate(bat(T6['ver']+.35,T6['set']))]
[pe(t,-8-1.7*j,j,.3*(-1)**j) for j,t in enumerate(bat(T6['set']+.35,T6['aca']))]; folha(T6['set']+.38,-12); folha(T6['aca']+.05,-10); put(sub(1.6,70,34),T6['aca']+.05,-9)
# 7 por quê, fome, medo, transe
[letra for letra in ()]; [folha(T7['ini']+.35+j*.2,-20,(-.5,.5)[j%2],1.5) for j in range(6)]; folha(52.4,-10); folha(T7['teo']+.05,-11)
for k,d in(('fome',-6),('medo',-3)): put(sub(1.6,80,30),T7[k]+.08,d); folha(T7[k]+.02,d-4); madeira(T7[k]+.1,d-4,.75,1300)
camada(384401,[T7['de'],T7['cid'],T7['tr']+.3,T7['tr']+.36],[0,.8,1,0],-14,a=20); [pe(t,-8,j,.3*(-1)**j) for j,t in enumerate(bat(T7['de']+.3,T7['tr']-.05))]; folha(T7['cid']+.05,-11); tf=T7['tr']+.34; put(whoosh(.5,140,1500,.85),T7['de']+.2,-13)
# ---- música: a posição na gravação segue a batida da dança; "freia" quando a música morre
x=ld(F(695628)); n=int(DUR*SR); g=np.arange(n)/SR; x/=np.sqrt((x**2).mean()); mu=np.zeros((2,n))
def trecho(a,b,pos,vel=1.,freia=.4,db=0,lp=None,ent=.02):
    i,j=int(a*SR),int(b*SR); u=np.arange(j-i)/SR; v=vel*np.clip((b-a-u)/freia,0,1)**.7; q=(pos+np.cumsum(v)/SR)*SR; y=np.stack([np.interp(q,np.arange(x.shape[1]),c) for c in x]); y=bp(y,None,lp) if lp else y; mu[:,i:j]+=y*np.minimum(1,u/ent)*np.minimum(1,(b-a-u)/.06)*10**(db/20)
trecho(.55,T2['mus']+.1,0.,1.,.5,0); trecho(14.55,S0+.12,12.,1.,.35,-.5,ent=.5); trecho(S0,T6['pro']+.05,32.,.75,.35,-1,3200)
trecho(T6['set']+.58,T6['aca']+.35,0.,.75,1.5,-2,3000); trecho(51.55,57.05,0.,.5,.02,-4,2600,.6); trecho(57.05,tf+.02,4.,.75,.2,1.,4200)
put(mu*.09,0,-8,'mus')
bo=lambda a,b,db:mus(F(260864),a,b,db,fi=.6,fo=.5)                              # bordão grave de gaita
bo(S0,T6['pro'],-17); bo(51.4,tf,-17); put(pad((45,52,57,60),T6['sap']+1.6-T6['lev'],1.,1.6,1400),T6['lev']+.1,-17,'mus')
mistura(abaixa=(.84,.80,.87))
