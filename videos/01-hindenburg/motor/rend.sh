N=$(python3 -c "import json;print(round(json.load(open('timing.json'))['dur']*30))"); mkdir -p r; rm -f r/*.mp4
Q=$((N/16+1)); seq 0 15 | xargs -P4 -I{} bash -c 'a=$(({}*'$Q')); b=$((a+'$Q')); [ $b -gt '$N' ] && b='$N'; python3 cenas.py r/$(printf %02d {}).mp4 $a $b 13 2>&1 | grep -v WARN'
for f in r/[0-9]*.mp4; do echo "file '$PWD/$f'"; done > r/l.txt; ffmpeg -v error -y -f concat -safe 0 -i r/l.txt -c copy r/v.mp4; echo FEITO >> r/fim
