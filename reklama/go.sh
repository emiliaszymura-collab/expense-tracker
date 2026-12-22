#!/bin/bash
# go.sh nazwa — render 60 fps z rozmyciem ruchu, wersja z muzyką i bez
cd "$(dirname "$0")"; n=$1; rm -rf f_$n; mkdir f_$n
sed "s#/ad.html#/$n.html#; s#/f/#/f_$n/#" shot.cjs > shot_$n.cjs
for k in 0 1 2 3; do node shot_$n.cjs frames $k 4 4 60 & done; wait
V="tmix=frames=4:weights='1 1 1 1',select='eq(mod(n,4),3)',setpts=N/60/TB,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
ffmpeg -v error -y -framerate 240 -i f_$n/%06d.jpg -i $n.wav -vf "$V" -r 60 -c:v libx264 -preset medium -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart $n.mp4
ffmpeg -v error -y -i $n.mp4 -i ${n}_sfx.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart ${n}_bez_muzyki.mp4
rm -rf f_$n; echo GOTOWE $n
