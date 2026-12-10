#!/bin/sh
cd "$(dirname "$0")"
for p in 7 13 101 1009 65537 998244353 1000000007 2147483629; do
 for s in 1 2 3; do nice -n 19 python3 -I g1_numeric_v2.py $p $s 2:3 3:3; done
done
for p in 65537 1000000007; do nice -n 19 python3 -I g1_numeric_v2.py $p 11 4:2; mv g1v2_p${p}_s11.json g1v2_m4_p${p}_s11.json; done
echo SWEEP_DONE
