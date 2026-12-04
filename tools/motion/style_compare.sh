#!/usr/bin/env bash
# Left: the same scene as illustration + AI video (if we have it). Right: photoreal sepia + AI video.
set -e
jd=$1; old=$2; out=$3
font=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
cd "$jd"; : > list.txt
for v in out/p*.mp4; do
  n=$(basename "$v" .mp4)
  o=$(python3 -c "import json;print(json.load(open('pairs.json')).get('$n') or '')")
  if [ -n "$o" ] && [ -f "$old/$o.mp4" ]; then
    ffmpeg -y -loglevel error -i "$old/$o.mp4" -i "$v" -filter_complex \
      "[0:v]scale=832:480,fps=24,drawtext=fontfile=$font:text='ILLUSTRATION (now)':x=12:y=12:fontsize=24:fontcolor=white:box=1:boxcolor=black@0.6[a];\
       [1:v]scale=832:480,fps=24,drawtext=fontfile=$font:text='PHOTOREAL SEPIA':x=12:y=12:fontsize=24:fontcolor=yellow:box=1:boxcolor=black@0.6[b];\
       [a][b]hstack=shortest=1,format=yuv420p[v]" -map "[v]" -t 4 -c:v libx264 -crf 20 "cmp-$n.mp4"
  else
    ffmpeg -y -loglevel error -i "$v" -filter_complex \
      "[0:v]scale=832:480,fps=24,drawtext=fontfile=$font:text='PHOTOREAL SEPIA (new scene)':x=12:y=12:fontsize=24:fontcolor=yellow:box=1:boxcolor=black@0.6,pad=1664:480:416:0:black,format=yuv420p[v]" \
      -map "[v]" -t 4 -c:v libx264 -crf 20 "cmp-$n.mp4"
  fi
  echo "file 'cmp-$n.mp4'" >> list.txt
done
ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy "$out"
