# tempos.py: lê a narração e escreve tempos.json + fila.txt (quais quadros do 3D cada cena precisa)
import json,os,math; A=os.path.dirname(os.path.abspath(__file__)); T=json.load(open(A+'/../timing.json')); i=lambda k:T[k]['s']; f=lambda k:T[k]['e']
def p(k,w,n=0,fim=False): c=[x for x in T[k]['w'] if x[0].startswith(w)]; assert len(c)>n,(k,w,[x[0] for x in T[k]['w']]); return c[n][2 if fim else 1]
M=dict(moeda=p('a','dia')-.75,versalhes=p('a','versalhes')-.30,rei=p('a','rei')-.30,quebra=p('a','quebrado')-.02,povo=p('a','quem')-.15,carta=p('b','rei')-.45,fogo=p('b','estopim')-.55,praca=i('c')-.55,armas=p('c','armas'),desce=i('d')-.95,mil=p('d','trinta'),falta=p('d','falta')-.25,bastilha=p('d','ela')-.10,tiros=i('e'),thev=i('e')+1.85,ponte=p('e','então')-.55,cai=p('e','ponte')+.25,dentro=p('e','dentro')-.15,sete=p('e','sete'),rei2=i('f')-1.0,nao=p('f','não'),revol=p('f','revolução'),dur=T['dur'])
r=lambda x:round(x,3); K={}
K['moeda']=dict(t0=M['moeda'],enche=r(M['versalhes']-M['moeda']),vira=r(M['rei']-M['moeda']),n=r(M['quebra']+1.0-M['moeda']))
K['chuva']=dict(t0=M['povo']-.2,n=1.9); K['carta']=dict(t0=M['carta'],abre=.75,perto=r(M['fogo']-.1-M['carta']),n=r(M['fogo']+1.5-M['carta']))
z=M['desce']; K['fuzis']=dict(t0=z,sobe=r(M['mil']-.5-z),mergulha=r(M['falta']-z),fim=r(M['bastilha']-z+.15),n=r(M['bastilha']-z+.2),alvo_y=7.5)
z=M['bastilha']-.75; t=M['tiros']; K['canhao']=dict(t0=z,tiros=[r(t-.47-z),r(t+1.15-z)],dur=r(M['thev']+1.-z),n=r(M['thev']+.8-z),x=-.25,y=-.1,giro=.30)
z=M['ponte']; s=M['sete']; K['ponte']=dict(t0=z,cai=r(M['cai']-z),dentro=r(M['dentro']+.25-z),fim=r(M['rei2']+1.-z),fundo=26,luzes=[r(s-.55+.17*j-z) for j in range(7)],n=r(M['rei2']+1.3-z))
z=M['rei2']; K['rei']=dict(t0=z,clareia=r(M['nao']-z),quebra=r(M['revol']-z),n=r(M['revol']-z+2.0))
json.dump(K,open(A+'/tempos.json','w'),indent=0); json.dump(M,open(A+'/marcas.json','w'),indent=0)
tot=0
for c in K: n=math.ceil(K[c]['n']*30)+1; tot+=n; print(c,n,'t0 %.2f'%K[c]['t0'])
print('total',tot,{a:round(b,2) for a,b in M.items()})
