#!/bin/bash
# refaz os quadros (todos ou os pedidos) em paralelo e monta a folha de conferência
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1
k="${@:-$(python3 -c 'import quadros;print(*quadros.F)')}"; printf '%s\n' $k | xargs -P4 -n3 python3 quadros.py 2>&1 | grep -v WARN
f=(); if [ $# -gt 0 ]; then for x in $k; do f+=(quadros/0${x#0}-*.jpg); done; else f=(quadros/[0-9]*.jpg); fi
montage -label '%t' "${f[@]}" -resize 430x764 -tile ${COL:-7}x -geometry +5+5 quadros/_folha.jpg
