#!/usr/bin/env bash
# Side-by-side per scene: left = today's still with slow zoom, right = AI video. Joined into one file.
set -e
jd=$1; out=$2
cd "$jd"
font=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
: > list.txt
for v in out/*.mp4; do
  n=$(basename "$v" .mp4)
  ffmpeg -y -loglevel error -loop 1 -i "$n.jpg" -i "$v" -filter_complex \
    "[0:v]scale=1664:960,zoompan=z='1+0.0015*on':d=97:s=832x480:fps=24,drawtext=fontfile=$font:text='NOW':x=12:y=12:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.6[a];\
     [1:v]scale=832:480,fps=24,drawtext=fontfile=$font:text='AI VIDEO':x=12:y=12:fontsize=26:fontcolor=yellow:box=1:boxcolor=black@0.6[b];\
     [a][b]hstack=shortest=1,format=yuv420p[v]" -map "[v]" -t 4 -c:v libx264 -crf 20 "cmp-$n.mp4"
  echo "file 'cmp-$n.mp4'" >> list.txt
done
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy "$out"
