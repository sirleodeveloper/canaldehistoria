# bl/bin/python b3/run.py <cena> <quadros: a:b:passo | lista> [pct] [spp]
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,shots
nm,fr=sys.argv[1:3]; pct=int(sys.argv[3]) if len(sys.argv)>3 else 67; spp=int(sys.argv[4]) if len(sys.argv)>4 else 0
s,n=getattr(shots,'s_'+nm)(pct,spp); fs=range(*[int(x) if x else d for x,d in zip((fr+'::').split(':')[:3],(0,n,1))]) if ':' in fr else [int(x) for x in fr.split(',')]
out=f'{shots.B}fq/{nm}' if pct>=60 else f'{shots.B}pv/{nm}'; os.makedirs(out,exist_ok=True); print('quadros',n,flush=True)
if os.environ.get('UM'): s.render.threads_mode='FIXED'; s.render.threads=1
for f in fs:
  p=f'{out}/{f:04d}.jpg'
  if pct>=60 and os.path.exists(p): continue
  s.frame_set(f); s.render.filepath=p+'.tmp.jpg'; t=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.jpg',p); print('Q',nm,f,round(time.time()-t,1),flush=True)
