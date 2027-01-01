C=https://images.metmuseum.org/CRDImages
g(){ curl -sL -m 70 -A asset-fetch/1.0 -o med/$1.jpg -w "$1 %{http_code} %{size_download}\n" "$C/$2"; }; export -f g; export C
xargs -P5 -n2 bash -c 'g $0 $1' <<L
moeda es/original/DP-19402-063.jpg
rei dp/original/DP819231.jpg
thevenin dp/original/DP820481.jpg
fuzil aa/original/DT5020.jpg
moeda2 es/original/DP-19402-065.jpg
versalhes ad/original/DT2502.jpg
palaisroyal dp/original/DP-39861-001.jpg
promenade dp/original/DT4549.jpg
padeiro ep/original/DP366472.jpg
mosnier ep/original/ep62.122.69.R.jpg
natureza ep/original/DT1570.jpg
luisfig ad/original/DT2093.jpg
brioche ep/original/DP-13655-001.jpg
aniv dp/original/DR287.jpg
L
