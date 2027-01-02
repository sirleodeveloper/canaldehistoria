#!/bin/bash
# gera os quadros em paralelo: folha.sh [nomes]
cd "$(dirname "$0")"; n=(${@:-1a 1b 1c 2 3a 3b 4 5a 5b 6 7a 7b 7c 8a 8b 9a 9b 9c}); printf '%s\n' "${n[@]}" | OMP_NUM_THREADS=1 xargs -P4 -I{} python3 quadros.py {}
python3 - <<'P'
import cv2,glob,numpy as np
f=sorted(glob.glob('quadros/0*.jpg')); I=[cv2.resize(cv2.imread(x),(360,640),interpolation=3) for x in f]
while len(I)%6: I.append(I[0]*0+60)
cv2.imwrite('quadros/folha.jpg',np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)]),[1,92])
P
