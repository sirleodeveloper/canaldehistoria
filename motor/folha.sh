# folha.sh t1 t2 ... -> fo.jpg com esses instantes (4 processos). Rodar na pasta do vídeo.
rm -f fo_*.jpg; n=$#; i=10; L=""; while [ $# -gt 0 ]; do q=$(( n>24?6:(n+3)/4 )); [ $q -gt 6 ] && q=6; a="${@:1:$q}"; shift $(( $#<q?$#:q )); printf '%s\n' "$i $a"; i=$((i+1)); done | xargs -P4 -I{} bash -c 'set -- {}; n=$1; shift; python3 cenas.py folha fo_$n.jpg "$@" 2>&1 | grep -v WARN | tail -4'
python3 -c "
import cv2,numpy as np,glob
I=[cv2.imread(f) for f in sorted(glob.glob('fo_*.jpg'))]; w=max(i.shape[1] for i in I); cv2.imwrite('fo.jpg',np.vstack([np.pad(i,((0,0),(0,w-i.shape[1]),(0,0))) for i in I]))"; rm -f fo_*.jpg
