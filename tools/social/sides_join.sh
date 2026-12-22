#!/bin/bash
# Join the five parts and add the film's own soundtrack
cd "$(dirname "$0")/../../.cache/soc"; ffmpeg -v error -y -f concat -i sl.txt -ss 27 -t 50 -i ../aud/film_mix.wav -filter_complex "[1:a]afade=t=in:d=0.8,afade=t=out:st=48.2:d=1.8,loudnorm=I=-16:TP=-1.5:LRA=14,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k -movflags +faststart -shortest "$1"
