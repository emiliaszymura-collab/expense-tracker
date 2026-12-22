#!/bin/bash
cd "$(dirname "$0")"; export TH=1 SKIP=1
w(){ python3 film.py a 40 .55 $1-33:4; python3 film.py b 40 .55 $1-31:4; python3 film.py c 40 .55 $1-39:4; python3 film.py d 40 .55 $1-25:4; python3 film.py e 40 .55 $1-59:4; }
for k in 0 1 2 3; do w $k > run_$k.log 2>&1 & done; wait; echo KONIEC > run_done
