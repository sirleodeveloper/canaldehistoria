# montar_voz.py roteiro.json pasta_tomadas pausas.json  -> voz/narracao.wav, timing.json  (Python do VoxCPM)
# mede cada tomada (qualidade, semelhança com a voz do canal, fidelidade do texto), fica com a melhor e junta.
# pausas.json: {"bloco": segundos antes dele, "fim": s, "troca": {"palavra ouvida":"palavra certa"}, "fixa": {"bloco": semente}, "dentro": {"bloco":[["palavra", segundos a mais (ou a menos, se negativo) no silêncio antes dela, qual ocorrência (0, 1...)]]}}
import sys,json,glob,os,re,subprocess,difflib,numpy as np,librosa,soundfile as sf
from pathlib import Path
from scipy.signal import butter,sosfiltfilt,sosfilt
A=Path(__file__).resolve().parent; SR=48000; R=json.load(open(sys.argv[1])); P=sys.argv[2]; G=json.load(open(sys.argv[3])); C=Path(P)/'medidas.json'
M=json.load(open(C)) if C.exists() else {}; F=[f for f in sorted(glob.glob(P+'/*_*.wav')) if Path(f).stem not in M]
nr=lambda w:re.sub(r'[^\w]','',w.lower())
if F:
    subprocess.run([str(Path.home()/'tools/voicestudio/.venv/bin/python'),'-c','''
import sys,json
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4); o={}
for f in sys.argv[2:]:
    s,_=m.transcribe(f,language='pt',word_timestamps=True,beam_size=3); o[f]=[[x.word.strip(),round(x.start,3),round(x.end,3)] for g in s for x in g.words]
json.dump(o,open(sys.argv[1],'w'))''','/tmp/_asr.json',*F],check=True,env=dict(os.environ,HF_HUB_OFFLINE='1')); W=json.load(open('/tmp/_asr.json'))
    from resemblyzer import VoiceEncoder,preprocess_wav; from speechmos import dnsmos
    v=VoiceEncoder('cpu',verbose=False); emb=lambda f:v.embed_utterance(preprocess_wav(f)); E=emb(os.environ.get('VOZ',str(A.parent/'vozes/voz_canal.wav')))
    for f in F: y,_=librosa.load(f,sr=16000); d=dnsmos.run(y/abs(y).max()*.7,16000); M[Path(f).stem]=dict(igual=float(emb(f)@E),sig=float(d['sig_mos']),p808=float(d['p808_mos']),w=W[f])
    json.dump(M,open(C,'w'),ensure_ascii=False)
def harm(y,A=14.):                                             # tira o sopro entre os harmônicos da voz
    from scipy.ndimage import gaussian_filter1d
    n=4096; h=480; S=librosa.stft(y,n_fft=n,hop_length=h,win_length=3600); fr=np.arange(S.shape[0])*SR/n; f0,_,pv=librosa.pyin(y,fmin=60,fmax=260,sr=SR,frame_length=4096,hop_length=h,resolution=.05); f0=np.nan_to_num(f0)[:S.shape[1]]; H=np.ones(S.shape)
    for t in np.nonzero(f0>0)[0]: d=np.abs(fr/f0[t]-np.round(fr/f0[t])); H[:,t]=10**(-A*np.interp(fr,[0,100,2500,4500,7000,9000],[.4,1,1,.6,.25,0])*min(1,pv[t]*2.5)*np.clip((d-.2)/.18,0,1)/20)
    return librosa.istft(S*gaussian_filter1d(H,1.,axis=1),hop_length=h,win_length=3600,n_fft=n,length=len(y))
def limpa(n):                                                  # harm guardado em disco: ajustar só as pausas fica rápido
    c=Path(P)/f'.limpa_{n}.npy'; f=f'{P}/{n}.wav'
    if not c.exists() or c.stat().st_mtime<os.path.getmtime(f): np.save(c,harm(sf.read(f)[0].astype('f8')))
    return np.load(c)
def peak(x,f,g,q=.8):
    from scipy.signal import lfilter
    a=10**(g/40); w=2*np.pi*f/SR; s=np.sin(w)/2/q; b=np.array([1+s*a,-2*np.cos(w),1-s*a]); c=np.array([1+s/a,-2*np.cos(w),1-s/a]); return lfilter(b/c[0],c/c[0],x)
num={'1789':'mil','12':'doze','14':'catorze','30':'trinta','30000':'trinta','7':'sete'}; num.update({nr(a):b for a,b in G.get('troca',{}).items()}); t=0; T={}; O=[]
for k,txt in R.items():
    alvo=' '.join(num.get(nr(w),nr(w)) for w in txt.split()); c=[]
    for n,m in M.items():
        if n.rsplit('_',1)[0]!=k: continue
        ou=' '.join(num.get(nr(w[0]),nr(w[0])) for w in m['w']); fi=difflib.SequenceMatcher(None,alvo.split(),ou.split()).ratio(); c.append((m['p808']+m['sig']*.6+2*m['igual']+2.5*fi,n,fi,ou)); print(k,n,'nota %.2f texto %.2f p808 %.2f igual %.2f |'%(c[-1][0],fi,m['p808'],m['igual']),ou)
    n=f"{k}_{G['fixa'][k]}" if k in G.get('fixa',{}) else max(c)[1]; print('  ->',n); y=limpa(n); w=[[num.get(nr(a),nr(a)),b,e] for a,b,e in M[n]['w']]; e=librosa.feature.rms(y=y,frame_length=960,hop_length=240)[0]; lim=e.max()*.02; z=np.nonzero(e>lim)[0]; a=max(0,z[0]/200-.03); b=min(len(y)/SR,z[-1]/200+.08)
    for pal,ex,*nn in G.get('dentro',{}).get(k,[]):                # abre uma pausa no silêncio antes da palavra
        i=[i for i,x in enumerate(w) if x[0]==pal or (len(pal)>2 and x[0].startswith(pal))][nn[0] if nn else 0]; m0=int((w[i-1][1]+w[i-1][2])/2*200); m1=int((w[i][1]+w[i][2])/2*200); baixo=np.r_[0,(e[m0:m1]<lim*1.6).astype(int),0]; d0=np.nonzero(np.diff(baixo))[0].reshape(-1,2); sil=max(d0,key=lambda u:u[1]-u[0]) if len(d0) else (0,0)
        j=m0+(int(sum(sil))//2 if sil[1]>sil[0] else int(np.argmin(np.convolve(e[m0:m1],np.ones(8)/8,'same')))); print('   silêncio antes de',pal,'%.2f s'%((sil[1]-sil[0])/200)); ex=max(ex,-max(0,(sil[1]-sil[0])/200-.16)); p=j*240; q=480; v=int(max(0,-ex)*SR/2); L=y[:p-v].copy(); L[-q:]*=np.linspace(1,0,q); D=y[p+v:].copy(); D[:q]*=np.linspace(0,1,q); y=np.concatenate([L,np.zeros(int(max(0,ex)*SR)),D]); e=np.concatenate([e[:j-v//240],np.zeros(int(max(0,ex)*200)),e[j+v//240:]]); b+=ex
        for x in w[i:]: x[1]=max(x[1],(p+v)/SR)+ex; x[2]+=ex
        w[i-1][2]=min(w[i-1][2],(p-v)/SR)
    x=y[int(a*SR):int(b*SR)].copy(); x[:480]*=np.linspace(0,1,480); x[-2400:]*=np.linspace(1,0,2400); x*=.1/np.sqrt((x[np.abs(x)>.01]**2).mean()); t+=G.get(k,.5); O.append((t,x)); T[k]=dict(s=round(t+.03,3),e=round(t+len(x)/SR-.08,3),w=[[q[0],round(t+max(0,q[1]-a),3),round(t+q[2]-a,3)] for q in w]); t+=len(x)/SR
T['dur']=round(t+G.get('fim',2),2); v=np.zeros(int((t+1)*SR))
for p,x in O: v[int(p*SR):int(p*SR)+len(x)]+=x
v=sosfiltfilt(butter(2,60,'hp',fs=SR,output='sos'),v)
for f,g,q in((125,1.5,.8),(330,-2,.9),(3400,2.5,.7),(10000,2.5,.6)): v=peak(v,f,g,q)
b=sosfiltfilt(butter(2,[5200,9500],'bp',fs=SR,output='sos'),v); e=np.sqrt(sosfilt(butter(1,40,'lp',fs=SR,output='sos'),b**2).clip(1e-12)); v-=b*(1-np.minimum(1,(np.percentile(e,93)/np.maximum(e,1e-9))**.6))
sf.write('voz/narracao.wav',(v/np.abs(v).max()*.8).astype('f4'),SR); json.dump(T,open('timing.json','w'),ensure_ascii=False); print('duração',T['dur'],{k:(T[k]['s'],T[k]['e']) for k in R})
