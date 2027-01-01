import sys,glob
from PIL import Image,ImageDraw
d,o,n,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); F=sorted(glob.glob(d+'/*.jpg')); h=w*16//9
if len(sys.argv)>6: F=F[int(sys.argv[5]):int(sys.argv[6])]
c=Image.new('RGB',(n*w,(len(F)+n-1)//n*h))
for i,f in enumerate(F):
  m=Image.open(f).resize((w,h)); ImageDraw.Draw(m).text((6,4),f.split('/')[-1][:-4],fill='yellow'); c.paste(m,(i%n*w,i//n*h))
c.save(o)
