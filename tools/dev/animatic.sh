#!/bin/bash
# animatic.sh start end step : small frames along the film, tiled 6 across with times
cd "$(dirname "$0")/../.."; rm -f .cache/an_*.jpg; J="["; for t in $(seq $1 $3 $2); do J+="{\"T\":$t,\"o\":\".cache/an_$(printf %05.1f $t).jpg\",\"w\":640,\"h\":360,\"n\":2},"; done; bash tools/dev/s.sh "${J%,}]" $4 | grep -v -e warn -e '^.cache' ; n=$(ls .cache/an_*.jpg | wc -l)
ls .cache/an_*.jpg | sed "s/.*/file '&'/;s#.cache/##" > .cache/an.txt; ffmpeg -v error -y -r 1 -f concat -safe 0 -i .cache/an.txt -vf "scale=400:225,drawtext=fontfile='C\:/Windows/Fonts/arial.ttf':text='%{eif\:$1+n*$3\:d}s':x=6:y=6:fontsize=20:fontcolor=white:box=1:boxcolor=black@.5,tile=5x$(( (n+4)/5 ))" -frames:v 1 .cache/animatic.jpg; echo $n frames
