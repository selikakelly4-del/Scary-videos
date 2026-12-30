#!/bin/bash
# Usage: ./build.sh output-name.mp4   (run inside a working copy of maker/)
set -e
mkdir -p a; [ -f time.json ] || python3 audio.py
python3 render.py r 0 2 & A=$!; python3 render.py r 1 2 & B=$!; wait $A; wait $B
printf "file p0.mp4\nfile p1.mp4\n" > c.txt
ffmpeg -y -v error -f concat -i c.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 25 -maxrate 7M -bufsize 14M -pix_fmt yuv420p -c:a aac -b:a 192k -af loudnorm=I=-15:TP=-1.5 -ar 48000 -movflags +faststart -shortest "$1"
ls -la "$1"
