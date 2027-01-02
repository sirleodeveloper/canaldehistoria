#!/bin/bash
# refaz só alguns pedaços e exporta: refaz.sh 2 3 11
N=$(python3 -c "import json;print(round(json.load(open('timing.json'))['dur']*30))"); export OMP_NUM_THREADS=1
for i in $@; do echo "$(printf r/%02d.mp4 $i) $((N*i/24)) $((N*(i+1)/24))"; done | xargs -r -P4 -L1 python3 anima.py
ffmpeg -v error -y -f concat -safe 0 -i r/l.txt -c copy v.mp4 && python3 trilha.py 2>&1 | grep -v Xing && ffmpeg -y -v error -i v.mp4 -i mix.wav -t $(python3 -c "import json;print(json.load(open(\"timing.json\"))[\"dur\"])") -af afade=t=out:st=59.4:d=0.3 -c:v libx264 -preset fast -crf 24 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart guerra-dos-emus.mp4 && echo pronto
