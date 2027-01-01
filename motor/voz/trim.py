import json,librosa,soundfile as sf,numpy as np
L=json.load(open('lines.json'))
for k in L:
  y,sr=librosa.load(f'nv/l/{k}_0.wav',sr=None)
  if k=='l': # corta a repetição: procura o 3o bloco de fala
    pass
  iv=librosa.effects.split(y,top_db=34,frame_length=1024,hop_length=256); iv=[v for v in iv if v[1]-v[0]>.05*sr]; M=[iv[0]]
  for v in iv[1:]:
    if v[0]-M[-1][1]<.12*sr: M[-1]=np.array([M[-1][0],v[1]])
    else: M.append(v)
  if k=='l': print('l blocos',[(round(a/sr,2),round(b/sr,2)) for a,b in M]); M=M[:2] if len(M)>2 else M
  p=int(.05*sr); o=[]
  for n,(a,b) in enumerate(M):
    s=y[max(0,a-p):min(len(y),b+int(.09*sr))].copy(); f=int(.015*sr); s[:f]*=np.linspace(0,1,f); s[-f*2:]*=np.linspace(1,0,f*2); o.append(s)
    if n<len(M)-1: o.append(np.zeros(int(min(max(0,(M[n+1][0]-b)/sr-.14),.34)*sr)))
  z=np.concatenate(o); sf.write(f'vn/{k}.wav',z,sr); print(k,round(len(y)/sr,1),'->',round(len(z)/sr,2),end='; ')
