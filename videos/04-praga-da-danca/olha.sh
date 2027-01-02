#!/bin/bash
# folha de conferência: olha.sh saida t1 t2 .. (6 por linha, em paralelo)
o=$1; shift; n=0; while [ $# -gt 0 ]; do n=$((n+1)); OMP_NUM_THREADS=1 timeout 110 python3 anima.py folha quadros/_p$$_$n.jpg ${@:1:6} 2>&1 | tail -3 & [ $# -gt 6 ] && shift 6 || shift $#; done; wait; convert $(seq -f quadros/_p$$_%g.jpg 1 $n) -append $o; rm -f quadros/_p$$_*.jpg
