# fs.sh t1 t2 ... -> fo.jpg (linhas de 6, em paralelo)
rm -f fo_*.jpg; i=0; while [ $# -gt 0 ]; do a="${@:1:6}"; shift $(( $#<6?$#:6 )); python3 cenas.py folha fo_$i.jpg $a 2>&1 | grep -v WARN | tail -3 & i=$((i+1)); done; wait
python3 -c "
import cv2,numpy as np,glob
I=[cv2.imread(f) for f in sorted(glob.glob('fo_*.jpg'))]; w=max(i.shape[1] for i in I); cv2.imwrite('fo.jpg',np.vstack([np.pad(i,((0,0),(0,w-i.shape[1]),(0,0))) for i in I]))"
