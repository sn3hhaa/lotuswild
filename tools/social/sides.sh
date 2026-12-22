#!/bin/bash
# Three-side video, all five parts: typed project code | Blender side rendered by blender_side.py into .cache/bs/<shot> | finished film. Then sides_join.sh adds the sound.
cd "$(dirname "$0")/../.."; T=.cache/soc; OUT=${1:-$T}
typed() { [ -d $T/typed/$1 ] || node tools/social/typed.mjs "$@"; } # name codefile from to seconds
typed 1_valley blender/generate_terrain.py 18 82 10; typed 2_trees blender/generate_forest.py 22 86 9; typed 3_lotus blender/generate_lotus.py 5 60 10
typed 4_falls src/environment/Waterfalls.ts 6 24 11; typed 5_forest blender/build_scatter.py 5 81 10
part() { # name shot filmstart cropx [extra filter]
  local n=$(ls $T/typed/$1/*.jpg | wc -l) m=$(ls .cache/bs/$2/*.jpg | wc -l); [ "$n" = "$m" ] || { echo "$1: $n code frames, $m Blender frames"; return 1; }
  ffmpeg -v error -y -framerate 30 -i $T/typed/$1/%04d.jpg -framerate 30 -start_number 0 -i .cache/bs/$2/%04d.jpg -framerate 60 -start_number $(node -p "Math.round($3*60)") -i .cache/frames_1080p60/%05d.jpg -i $T/sides.png -filter_complex "[0:v]fps=60,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1[c];[1:v]fps=60,scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,setsar=1[b];[2:v]crop=660:1080:'$4':0,scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,setsar=1[f];[c][b][f]hstack=3$5[h];[3:v]format=yuva420p[l];[h][l]overlay[v]" -map "[v]" -frames:v $((n*2)) -r 60 -c:v libx264 -preset medium -crf 17 -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -threads 5 $OUT/side_$1.mp4 && echo "$1 ok"; }
(part 1_valley valley 44.05 590; part 2_trees trees 10.1 "660+30*t"; part 3_lotus lotus 33.05 "440+18*t") & (part 4_falls falls 55.6 640; part 5_forest forest 71 630 ",fade=t=out:st=8.5:d=1.2") & wait
