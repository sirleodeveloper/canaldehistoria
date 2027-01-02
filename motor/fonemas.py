# fonemas.py arquivo.wav[@ini-fim] ... -> mostra os sons ouvidos (IPA), para conferir pronúncia. "major" certo: m ɐ ʒ ɔ ɾ
# Python do VoxCPM. Modelo: huggingface facebook/wav2vec2-lv-60-espeak-cv-ft (config.json, vocab.json, pytorch_model.bin salvo como m.bin) em ~/tools/fonema
import sys,json,os,torch,librosa,numpy as np
from transformers import Wav2Vec2ForCTC,Wav2Vec2Config
D=os.path.expanduser('~/tools/fonema/'); torch.set_num_threads(3)
m=Wav2Vec2ForCTC(Wav2Vec2Config.from_json_file(D+'config.json')); sd=torch.load(D+'m.bin',map_location='cpu',weights_only=True)
sd={k.replace('conv.weight_g','conv.parametrizations.weight.original0').replace('conv.weight_v','conv.parametrizations.weight.original1') :v for k,v in sd.items()}
print(m.load_state_dict(sd,strict=False)); m.eval(); V={v:k for k,v in json.load(open(D+'vocab.json')).items()}
for a in sys.argv[1:]:
    f,*r=a.split('@'); y,_=librosa.load(f,sr=16000)
    if r: i,j=map(float,r[0].split('-')); y=y[int(i*16000):int(j*16000)]
    y=(y-y.mean())/(y.std()+1e-7)
    with torch.no_grad(): L=m(torch.tensor(y)[None].float()).logits[0].softmax(-1)
    p=-1; o=[]
    for t,(c,q) in enumerate(zip(L.argmax(-1).tolist(),L.max(-1).values.tolist())):
        if c!=p and c not in(0,1,2,3): 
            k=L[t].topk(3); o.append(V[c]+('' if q>.8 else '('+'/'.join(f'{V[int(x)]}{float(w):.1f}' for w,x in zip(k.values[1:],k.indices[1:]) if w>.08)+')'))
        p=c
    print(os.path.basename(f),' '.join(o),flush=True)
