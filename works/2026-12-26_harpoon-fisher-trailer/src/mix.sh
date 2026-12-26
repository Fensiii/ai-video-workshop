#!/bin/bash
# bash mix.sh en   → out/en.mp4（母版）和 out/en-web.mp4（网站用）
set -e; cd "$(dirname "$0")"; l=$1; mkdir -p out seg; order="sail fish deep isle night storm dream boss end"; : > seg/$l.txt; : > seg/$l.pcm
one(){ local k=$1 d=fr/$l-$1 n; n=$(ls $d/*.jpg | wc -l); local dur=$(python3 -c "print($n/60)") f="fade=in:st=0.15:d=0.25:alpha=1"
 [ $k = end ] || f="$f,fade=out:st=$(python3 -c "print($n/60-.3)"):d=0.25:alpha=1"
 ffmpeg -v error -y -framerate 60 -i $d/%04d.jpg -loop 1 -framerate 60 -t $dur -i cap/$l-$k.png -filter_complex "[1]format=rgba,$f[c];[0]scale=1920:1080,format=rgba[b];[b][c]overlay=0:0,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -frames:v $n -c:v libx264 -preset veryfast -crf 14 -threads 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 seg/$l-$k.mp4; }
i=0; for k in $order; do one $k & i=$((i+1)); [ $((i%3)) = 0 ] && wait; done; wait
for k in $order; do echo "file '$l-$k.mp4'" >> seg/$l.txt; python3 - $l $k <<'P'
import sys,glob,os
l,k=sys.argv[1:];n=len(glob.glob(f'fr/{l}-{k}/*.jpg'))*800*4;b=open(f'fr/{l}-{k}.pcm','rb').read()[:n]
open(f'seg/{l}.pcm','ab').write(b+bytes(n-len(b)))
P
done
D=$(python3 -c "import os;print(os.path.getsize('seg/$l.pcm')/192000)"); P="-f s16le -ar 48000 -ac 2"
ffmpeg -v error -y $P -i seg/$l.pcm $P -i music.pcm -filter_complex "[0]volume=0.75[a];[1]volume=0.9[b];[a][b]amix=inputs=2:normalize=0:duration=first,afade=t=out:st=$(python3 -c "print($D-1.4)"):d=1.4,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -t $D seg/$l.wav
ffmpeg -v error -y -f concat -safe 0 -i seg/$l.txt -c copy seg/$l-v.mp4
ffmpeg -v error -y -i seg/$l-v.mp4 -i seg/$l.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart out/$l.mp4
ffmpeg -v error -y -i out/$l.mp4 -c:v libx264 -preset medium -crf 25 -maxrate 4M -bufsize 8M -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart out/$l-web.mp4
ls -la out/$l*.mp4
