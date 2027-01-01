import json,soundfile as sf,numpy as np,librosa,sys
from faster_whisper import WhisperModel
L=json.load(open('lines.json')); G=dict(a=.12,b=.55,c=.45,d=.4,e=.35,f=.3,g=.8,h=.3,h2=.7,i=.6,j=.7,k=.45,k2=7.2,l=.9,m=.35,m2=.8,n=.35,n2=.45,o=.9,p=.45,p2=.9,q=.6,r=2.6)
sr=48000; t=.12; out=[]; tm={}
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=3)
for k in L:
  y,s=librosa.load(f'vn/{k}.wav',sr=sr); y,_=librosa.effects.trim(y,top_db=36,frame_length=2048,hop_length=256)
  y=y/np.sqrt((y[np.abs(y)>.01]**2).mean())*.12; y=np.pad(y,(0,int(.04*sr))); y16=librosa.resample(y,orig_sr=sr,target_sr=16000).astype(np.float32)
  sg,_=m.transcribe(np.pad(y16,(1600,8000)),language='pt',word_timestamps=True,initial_prompt='Hindenburg, hélio, hidrogênio, Werner.'); w=[(x.word.strip(),round(t+max(0,x.start-.1),2),round(t+x.end-.1,2)) for z in sg for x in z.words]
  d=len(y)/sr; tm[k]=dict(s=round(t,3),e=round(t+d,3),w=w); print(k,tm[k]['s'],tm[k]['e'],' '.join(x[0] for x in w),flush=True)
  out.append((int(t*sr),y)); t+=d+G[k]
tm['dur']=round(t,2); b=np.zeros(int((t+.1)*sr))
for o,y in out: b[o:o+len(y)]+=y
sf.write('voice2.wav',b,sr); json.dump(tm,open('timing2.json','w'),ensure_ascii=False,indent=0); print('dur',t)
