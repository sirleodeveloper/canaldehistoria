# recria os desenhos (pasta des/), que não ficam no git por serem grandes
mkdir -p des; python3 prep.py; python3 cut.py
printf '%s\n' "d1.py A() J()" "d1.py sea('mar1',11,15,15,.35)" "d1.py sea('mar2',12,20,19,.35)" "d1.py cloud('nuv1',21,900,420) cloud('nuv2',22,700,340)" "d2.py skel()" "d2.py cabine() mesa()" "d2.py piano() mao() gente()" | xargs -d '\n' -P4 -I{} sh -c 'python3 $1' _ {}
