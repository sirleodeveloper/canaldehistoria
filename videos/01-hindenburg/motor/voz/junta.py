import json,re,sys,numpy as np,librosa,soundfile as sf
from scipy.signal import butter,sosfiltfilt
from limpa import harm,peak,deess
SR=48000; A=json.load(open('asr.json')); G=json.load(open('gap.json'))
P={'ab':'ab_p6','cd':'cd_p6','e':'e_p2','f':'f_p2','gh':'gh_p2','i':'i_p4','j':'j_p2','k':'k_p2'}
DG={'30':'trinta','97':'noventa','62':'sessenta','1937':'mil','200':'duzentos','6':'seis'}
def nrm(w): w=re.sub(r'[^\w]','',w.lower()); return DG.get(w,w)
def pos(W,x): return next(i for i,w in enumerate(W) if nrm(w[0]).startswith(x))
cortes=dict(ab=('desapareceu',-1,'a','b'),cd=('cruzava',0,'c','d'),gh=('segundo',-1,'g','h'))
seg={}
for b,f in P.items():
    y,_=sf.read(f'm/{f}.wav'); y=harm(y.astype('f8'),SR,14); W=A[f]; e=librosa.feature.rms(y=y,frame_length=960,hop_length=240)[0]; e=np.pad(e,(0,9),mode='edge'); lim=e.max()*.018
    if b in cortes: w,o,k1,k2=cortes[b]; i=pos(W,w)+o; partes=[(k1,W[:i]),(k2,W[i:])]
    elif b=='k': partes=[('k',W[pos(W,'naquele'):])]
    else: partes=[(b,W)]
    for k,w in partes:
        if k=='g': w=w[:pos(w,'fogo')]
        # fala começa/termina no silêncio real em volta da transcrição
        i=int((w[0][1]+w[0][2])/2*200); 
        while i>0 and not (e[max(0,i-4):i+1]<lim).all(): i-=1
        j=int((w[-1][1]+w[-1][2])/2*200)
        while j<len(y)//240 and not (e[j:j+8]<lim).all(): j+=1
        a,c=max(0,i/200-.02),min(len(y)/SR,j/200+.05); x=y[int(a*SR):int(c*SR)].copy(); n=480; x[:n]*=np.linspace(0,1,n); x[-2400:]*=np.linspace(1,0,2400); x*=.1/np.sqrt((x[np.abs(x)>.01]**2).mean()); seg[k]=(x,a,w); print(k,round(a,2),round(c,2),' '.join(q[0] for q in w))
t=0; TM={}; O=[]
for k in 'abcdefghijk':
    x,a,w=seg[k]; t+=G[k]; O.append((t,x)); TM[k]=dict(s=round(t+.02,3),e=round(t+len(x)/SR-.05,3),w=[[nrm(q[0]),round(t+max(0,q[1]-a),3),round(t+q[2]-a,3)] for q in w]); t+=len(x)/SR
TM['dur']=round(t+G['fim'],2); v=np.zeros(int((t+1)*SR))
for p,x in O: v[int(p*SR):int(p*SR)+len(x)]+=x
v=sosfiltfilt(butter(2,60,'hp',fs=SR,output='sos'),v); v=peak(v,SR,125,1.5,.8); v=peak(v,SR,330,-2.,.9); v=peak(v,SR,3400,2.5,.7); v=peak(v,SR,10000,2.5,.6); v=deess(v,SR)
sf.write('narracao.wav',(v/np.abs(v).max()*.8).astype('f4'),SR); json.dump(TM,open('../timing.json','w'),ensure_ascii=False); print(TM['dur'],{k:(v['s'],v['e']) for k,v in TM.items() if k!='dur'})
