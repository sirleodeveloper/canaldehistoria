import sys,json; sys.path.insert(0,'b3')
from shots import *
cut={k:round(float(v),4) for k,v in CUT.items()}; n={k:N_(k) for k in CUT if k!='Z'}; n['R']=int((CUT['Z']-CUT['R'])*30)+2
json.dump(dict(tm={k:v for k,v in TM.items()},cut=cut,n=n),open('hf/cut2.json','w'))
ta=int(rel('N',W('n2','estourou'))*30); tz=int(rel('K',W('k2','uma'))*30)
tts=int(rel('T',W('p2','choque'))*30)-1; ttc=int(rel('T',W('p2','tocar'))*30)-1; tig=int(rel('J2',W('j','as'))*30)
pl=dict(A=(2,5),B=(1,5),K=(3,5),N=(3,6),J2=(3,5),C=(3,5),O=(2,5),T=(3,6),Q=(3,5),M=(3,6),G=(3,5),H=(3,6),E=(3,7),P=(3,7),F=(3,7),D=(3,5),I=(3,5),S=(2,6),R=(3,5)); L=[]
for k,(st,sp) in pl.items():
  N=n[k]; c=st*24
  for a in range(0,N,c): L.append((k,f'{a}:{min(N,a+c)}:{st}',sp))
  if st>1: L.append((k,f'{N-1}',sp))
L+=[('N',f'{ta-14}:{ta+16}:1',6),('N',f'{ta+16}:{ta+46}:1',6),('K',f'{tz-2}:{tz+26}:1',5),('K',f'{tz+26}:{n["K"]}:1',5),('T',f'{tts}:{tts+10}:1',6),('T',f'{ttc}:{ttc+14}:1',6)]
import itertools; fr={(k,f) for k,r,_ in L for f in (range(*map(int,r.split(':'))) if ':' in r else [int(r)])}; print('quadros',len(fr))
first=[(k,str((n[k]//2)//2*2),pl[k][1]) for k in('N','M','O','R','Q','T','S','H')]
open('fila.txt','w').write('\n'.join(f'{k} {f} 67 {s}' for k,f,s in first+L)+'\n'); print(len(L))
