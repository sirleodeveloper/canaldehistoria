#!/bin/bash
# gera os quadros em paralelo: folha.sh [nomes]
cd "$(dirname "$0")"; n=(${@:-1a 1b 2a 2b 2c 3a 3b 4a 4b 5a 5b 5c 6a 6b 6c}); printf '%s\n' "${n[@]}" | OMP_NUM_THREADS=1 xargs -P4 -I{} python3 quadros.py {}
python3 - <<'P'
import cv2,glob,numpy as np
I=[cv2.resize(cv2.imread(x),(360,640),interpolation=3) for x in sorted(glob.glob('quadros/0*.jpg'))]
while len(I)%5: I.append(I[0]*0+60)
cv2.imwrite('quadros/folha.jpg',np.vstack([np.hstack(I[i:i+5]) for i in range(0,len(I),5)]),[1,92])
P
