"""prévia para aprovação: quadros parados na hora da fala + narração"""
import json,glob,subprocess
T=json.load(open('timing.json')); h=lambda k,p,n=0:[w[1] for w in T[k]['w'] if w[0].startswith(p)][n]-.12
q=[('01a',0),('01b',h('a','mandou')),('01c',h('a','inimigo')),('02a',T['b']['s']-.2),('02b',h('b','vinte')),('02c',h('b','devoraram')),('03a',T['c']['s']-.2),('03b',h('c','pediram')),('03c',h('c','governo')),('04a',T['d']['s']-.2),('04b',h('d','depois')),('04c',h('d','arma')),('04d',h('d','só')),('05a',T['e']['s']-.2),('05b',h('e','mas')),('06a',T['f']['s']-.2),('06b',h('f','em')),('06c',h('f','mortes')),('07a',T['g']['s']-.2),('07b',h('g','não')),('07c',h('g','emus'))]
for a in q: print(a[0],round(a[1],2),end=' | ')
l=''
for (n,t),e in zip(q,[x[1] for x in q[1:]]+[T['dur']]): f=glob.glob(f'quadros/{n}-*.jpg')[0]; l+=f"file '{f[8:]}'\nduration {e-t:.3f}\n"
open('quadros/_l.txt','w').write(l+f"file '{f[8:]}'\n")
subprocess.run(f"ffmpeg -v error -y -f concat -i quadros/_l.txt -i voz/narracao.wav -t {T['dur']} -vf fps=30,scale=720:-2 -af loudnorm=I=-14:TP=-1 -c:v libx264 -preset veryfast -crf 24 -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 -movflags +faststart previa-guerra-dos-emus.mp4",shell=True,check=True)
