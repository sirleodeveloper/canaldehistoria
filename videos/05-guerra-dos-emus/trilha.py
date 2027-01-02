"""Trilha do vídeo 5: a marcha militar leva os soldados a sério; os emus, não. Ela tropeça quando a arma trava e volta mais alegre com os emus.
Cada som é de uma coisa que se vê (modelo: vídeo 4)."""
import sys,os,json; os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,'../../motor')
from som import *
M=json.load(open('marcas.json')); J=json.load(open('timing.json')); DUR=J['dur']; comeca(DUR); r=np.random.default_rng(5); T1,T2,T3,T4,T5,T6,T7=(M[f'T{i}'] for i in range(1,8)); V2='../02-revolucao-francesa/'
F=lambda n:next(p for p in(f'snd/{n}.mp3',f'../04-praga-da-danca/snd/{n}.mp3',f'../03-mona-lisa/snd/{n}.mp3',V2+f'v2/snd/{n}.mp3',V2+f'snd/{n}.mp3') if os.path.exists(p))
def camada(f,ts,vs,db,a=0,vel=1.,pan=0,lp=9000,bus='amb'):
    d=ts[-1]-ts[0]; x=ld(F(f),offset=a,duration=(d+.2)*vel); i=np.arange(min(int(d*SR),int(x.shape[1]/vel))); x=np.stack([np.interp(i*vel,np.arange(x.shape[1]),c) for c in x]); x=bp(x,120,lp); x/=np.sqrt((x**2).mean())*6+1e-9; put(curva(x,np.array(ts)-ts[0],vs),ts[0],db,bus,pan)
folha=lambda t,db=-12,pan=0,v=1.: (put(al(rec(F(547980),4.3,.55,fim=.25,vel=v)),t,db,pan=pan),put(sub(.5,120,60),t,db-8))
passa=lambda t,db=-10,d=.9,pan=0: (put(whoosh(d,160,2600,.55),t-.5*d,db,pan=pan),put(rec(F(547980),0,d,ini=.15,fim=.3),t-.5*d,db-3,pan=pan))
rasgo=lambda t,d,db: (put(rec(F(547980),0,d,ini=.05,fim=.15,vel=1.25),t,db),put(curva(np.stack([bp(ns(d),1500,9000)*(.4+.6*np.abs(bp(ns(d),None,40)/.04).clip(0,1.5))]*2),[0,.05,d-.08,d],[0,.3,.3,0]),t,db-2))
madeira=lambda t,db,v=1.,lp=2600: put(al(rec(F(336888),1.0,.6,fim=.35,vel=v,lp=lp)),t,db)
lapis=lambda t,d,db,a=.5: put(rec(F(336381),a,d,ini=.02,fim=.06),t,db)
carimbo=lambda t,db: (put(al(rec(F(470710),.45,.6,fim=.25,vel=.85)),t,db),put(sub(.9,95,42),t,db-2),madeira(t,db-6,.9,1500))
# batidas separadas de uma gravação (passos, cápsulas)
def golpes(f,n,sep=.14,dur=.3,a=0,d=None,k=480):
    p=ld(F(f),offset=a,duration=d); e=np.convolve((p**2).mean(0),np.ones(k)/k,'same')[::240]; t=[]
    for q in np.argsort(-e):
        if all(abs(q-z)*240/SR>sep for z in t) and 12<q<len(e)-dur*SR/240: t.append(q)
        if len(t)==n: break
    m=int(dur*SR); return [al(p[:,max(0,q*240-1900):q*240+m]*np.linspace(1,0,min(m+min(1900,q*240),p.shape[1]-max(0,q*240-1900)))[None]**.6) for q in sorted(t)]
TE=golpes(319224,8); CA=golpes(490309,9,.18,.5); DE=golpes(273395,6,.35,.3)
terra=lambda t,db,j=0,pan=0: (put(TE[j%len(TE)],t-.012,db,pan=pan),put(sub(.25,110,55),t,db-10))          # pata na terra
cap=lambda t,db,j=0,pan=0: put(CA[j%len(CA)],t-.012,db,pan=pan)                                            # cápsula de metal
bota=lambda t,db,j=0,pan=0: (put(DE[j%len(DE)],t-.012,db,pan=pan),put(sub(.3,105,50),t,db-7))
ronco=lambda t,db,v=1.,pan=0: put(rev(al(rec(F(861137),0,.45,ini=.004,fim=.12,vel=v)),.18),t,db,pan=pan)   # voz de emu de verdade
buz=lambda t,db: put(rev(rec(F(828939),.77,.72,ini=.01,fim=.12),.15),t,db)
def trote(a,b,f,db,pan=(0,0),n=2):
    for j,t in enumerate(np.arange(a,b,1/f)): terra(t+r.uniform(-.012,.012),db+r.uniform(-1.5,1),j,lp_(pan,(t-a)/(b-a)))
lp_=lambda p,u:p[0]+(p[1]-p[0])*u
def rajada(f,t,d,db,a=0,eco=.35): put(rev(rec(F(f),a,d,ini=.004,fim=.05),eco),t,db)
# ---- transições
for t,c,d in M['trans']: (rasgo(t,d,-9) if c=='f' else passa(t+d*.5,-10 if c=='p' else -7))
# 1 mapa com pegadas, tropa, emu de quepe
put(whoosh(.5,140,1800,.6),.05,-12); folha(.5,-7); [terra(.85+.125*j+.06,-9,j,-.5+.08*j) for j in range(13)]; folha(T1['aus'],-10)
for j,d in enumerate((.22,.42,.62)): bota(T1['man']+d+.33,-4,j,(-.4,.4,0)[j]); madeira(T1['man']+d+.33,-10,.8,1500)
put(whoosh(.4,160,2200,.7),T1['gue']-.42,-12); folha(T1['gue']+.12,-7); put(sub(1.5,86,34),T1['gue']+.12,-3)
put(whoosh(.55,120,1500,.7),T1['ini']+.12,-11); ronco(T1['ini']+.34,-9,.85); put(al(rec(F(547980),4.3,.4,fim=.2,vel=.9)),T1['pas']+.10,-15); madeira(T1['pas']+.10,-17,1.1,1500); folha(T1['pas']+.14,-19); ronco(T1['pas']+.80,-4)
# 2 caminha, mede, bando, trigo
for j,t in enumerate(np.arange(T2['ini']+.15,T2['ave']+.15,1/3.)): terra(t,-6,j,.5-.5*(t-T2['ini'])/1.6)
folha(T2['emu']+.12,-9); ronco(T2['ave']+.35,-9,.95); put(whoosh(.5,300,2600,.9),T2['alt']-.2,-13); bota(T2['alt']+.28,-4,1,.4); folha(T2['hom']+.1,-11)
for q in range(3): trote(T2['vin']+.1+.05*q,T2['dev'],5.3+q*.7,-13+min(2,q),((-.7,.3),(.6,-.5),(0,.2))[q])
camada(319224,[T2['vin'],T2['mil'],T2['dev'],T2['dev']+.3],[0,1,.8,0],-7,a=.4,vel=1.1); folha(T2['mil']+.06,-6); put(sub(1.8,80,30),T2['mil']+.06,-2); [ronco(T2['mil']+d,g,v,p_) for d,g,v,p_ in((.55,-9,1.1,-.5),(1.1,-11,.8,.6),(1.62,-9,.95,.1))]
for j in range(11): t=T2['dev']+.28+j*.155; put(al(rec(F(547980),4.3+.05*(j%3),.16,fim=.08,vel=1.6+.2*(j%2))),t,-9,pan=.5*(-1)**j)
ronco(T2['dev']+.95,-10,1.15,-.4); folha(T2['tri']+.1,-10)
# 3 fazendeiros, jornal, major, balas
[put(whoosh(.45,140,1700,.7),T3['ini']+d-.1,-13,pan=q) for d,q in((.1,-.4),(.28,.4))]; folha(T3['vet']+.1,-8); folha(T3['gue']+.05,-10)
lapis(T3['met']-.12,.12,-5,.6); lapis(T3['met'],.18,-5,1.5); madeira(T3['met']+.29,-3,.65,2200); cap(T3['met']+.30,-7,2); put(sub(1.,90,40),T3['met']+.29,-5); folha(T3['met']+.13,-12)
bota(T3['maj']+.28,-3,0); bota(T3['sol']+.23,-5,1,-.5); bota(T3['sol']+.43,-5,2,.5); folha(T3['maj']+.40,-11); folha(p_sol:=T3['sol']+.33,-13)
for j in range(20): cap(T3['dez']-.05+j*.052,-11+(j%3),j,r.uniform(-.6,.6))
put(rec(F(490309),0,1.3,ini=.02,fim=.5),T3['dez'],-7); folha(T3['dez']+.13,-9); put(sub(1.2,80,34),T3['dez']+.13,-5)
# 4 primeiro ataque, emboscada, trava, só 12
rajada(165394,T4['ata'],1.05,-8); trote(T4['ata']+.1,T4['esp']+.1,11,-14,(-.2,-.8)); trote(T4['ata']+.15,T4['esp'],9.7,-14,(.2,.8)); [ronco(T4['ata']+d,g,v,q) for d,g,v,q in((.12,-8,1.25,-.4),(.5,-9,1.1,.5))]; folha(T4['esp']+.1,-9)
trote(T4['dep']+.1,T4['mai'],4.6,-14,(-.5,.5)); [put(tick(1500),T4['emb']+.25+j*.27,-15-.3*j) for j in range(8)]; folha(T4['mai']+.05,-10); put(tock(),T4['mira'],-7); put(al(rec(F(336888),1.0,.25,fim=.15,vel=1.5)),T4['mira']+.02,-10)
rajada(165394,T4['arma']+.12,T4['tra']-.06-T4['arma']-.12,-6,eco=.15); tt=T4['tra']+.02; madeira(tt,-10,1.25,2500); cap(tt+.03,-14,1); put(tock(),tt+.10,-15); put(sub(1.2,90,36),tt+.06,-4); [cap(T4['arma']+.55+.09*j,-15,j,.2) for j in range(5)]; cap(tt+.42,-6,4); put(tock(),tt+.5,-6); ronco(tt+.52,-6,.9,-.5)
[put(tock(),T4['so']+.34+j*.045+.06,-15+.4*j,pan=-.5+.09*j) for j in range(12)]; folha(T4['doz']+.08,-6); put(sub(1.4,82,34),T4['doz']+.08,-4)
# 5 caminhão
camada(505820,[T5['ini']+.05,T5['ini']+.9,T5['mas'],T5['fim'],T5['fim']+.3],[0,1,.6,.6,0],-4,a=24,lp=6000); buz(T5['ini']+.45,-10); put(whoosh(.35,160,1900,.7),T5['met']-.3,-13); bota(T5['met']-.02,-7,1); madeira(T5['met']+.36,-3,.7,2200); cap(T5['met']+.37,-8,3); folha(T5['cam']+.1,-8)
trote(T5['mas']+.1,T5['fim'],13,-11,(.8,-.7)); trote(T5['mas']+.25,T5['fim'],11.6,-13,(.9,-.4)); ronco(T5['mas']+.62,-7,1.15,.3); ronco(T5['cor']+.3,-9,.95,-.4); buz(T5['cor']+.62,-13); folha(T5['cor']+.1,-9)
# 6 tanque, retirada, placar
put(curva(np.stack([bp(ns(2.),30,210)*(1+.7*np.sin(2*np.pi*11*T(2.)))]*2)*6,[0,.5,1.3,2.],[0,1,.6,0]),T6['ini']+.1,-9); [madeira(T6['ini']+.2+j*.14,-15,1.3,3000) for j in range(8)]; ronco(T6['eles']+.05,-7,.8)
for j in range(9): t=T6['bal']-.38+j*.085+.16; cap(t,-13,j,-.3+.06*j); put(tock(),t,-18)
folha(T6['tan']+.1,-8)
for j,t in enumerate(np.arange(T6['dez']+.15,T6['mor'],1/3.4)): bota(t,-9-.5*j,j,-.1*j)
for j,t in enumerate(np.arange(T6['exe']-.1,T6['emb']-.05,1/3.2)): terra(t,-7,j,.7-.2*j)
folha(T6['dez']+.55,-9); ronco(T6['emb']+.1,-7,1.05,.3)
[put(tick(1100+30*j),T6['con']+1.5*(j/17)**1.5,-17) for j in range(17)]; carimbo(T6['mil'],-7); trote(T6['mil']-.1,T6['vin']+.05,3.4,-11,(-.6,0)); folha(T6['vin']+.08,-7); put(sub(1.5,82,32),T6['vin']+.08,-5)
# 7 três pedidos, não, continuam
[folha(T7[k]+d,-8,q) for k,d,q in(('ped',.08,-.4),('ped',.60,0),('tres',.08,.4))]; folha(T7['tres']+.25,-13); t=T7['nao']; carimbo(t-.03,-15); put(sub(2.2,76,28),t,-10); camada(324893,[t+.3,t+.4,t+.6,t+.95],[0,1,.7,0],-15,a=2.)
[put(whoosh(.4,160,2000,.5),t+.25+.05*j,-18,pan=(j-1)*.6) for j in range(3)]
for j,t in enumerate(np.arange(T7['e']+.1,T7['emu']+.25,1/3.)): terra(t,-5,j,-.5+.2*j)
ronco(T7['emu']+.42,-5,.85); [(folha(T7['con']+d+.1,-17,q,1.5),ronco(T7['con']+d+.12,-14,1.1+.1*(j%3),q)) for j,(d,q) in enumerate(((.1,-.5),(.25,.5),(.4,.6),(.55,-.6),(.7,.1)))]; folha(T7['con']+.08,-9); ronco(DUR-.62,-5,.9)
# ---- música: a marcha freia e cai quando a arma trava; volta com os emus
x=ld('snd/liberty.ogg',duration=70); n=int(DUR*SR); x/=np.sqrt((x**2).mean()); mu=np.zeros((2,n))
# compressão leve: a banda vai de muito baixo a muito alto
e=np.sqrt(bp((x**2).mean(0),None,1.5).clip(1e-3)); x=x*(np.clip(e,.15,None)**-.45)
def trecho(a,b,pos,vel=1.,freia=.4,db=0,lp=None,ent=.02):
    i,j=int(a*SR),int(b*SR); u=np.arange(j-i)/SR; v=vel*np.clip((b-a-u)/freia,0,1)**.7; q=(pos+np.cumsum(v)/SR)*SR; y=np.stack([np.interp(q,np.arange(x.shape[1]),c) for c in x]); y=bp(y,None,lp) if lp else y; mu[:,i:j]+=y*np.minimum(1,u/ent)*np.minimum(1,(b-a-u)/.06)*10**(db/20)
MU=json.load(open('musica.json'))
for a,b,p_,v,f,d,l,en in MU: a,b=eval(a),eval(b); trecho(a,b,p_,v,f,d,l,en)
put(mu*.09,0,-8,'mus')
mistura(abaixa=(.84,.80,.87))
