#!/bin/bash
# sheet.sh "t1 t2 ..." [reload] : contact sheet of the real shot list at those times
cd "$(dirname "$0")/../.."; J="["; I=(); for t in $1; do J+="{\"T\":$t,\"o\":\".cache/T$t.jpg\",\"w\":1280,\"h\":720,\"n\":${N:-4}},"; I+=(-i .cache/T$t.jpg); done; bash tools/dev/s.sh "${J%,}]" $2
n=$(echo $1 | wc -w); L=""; for ((i=0;i<n;i++)); do x=$((i%2)); y=$((i/2)); L+="$((x*960))_$((y*540))|"; done; C=""; for ((i=0;i<n;i++)); do C+="[$i]scale=960:540[a$i];"; done; for ((i=0;i<n;i++)); do C+="[a$i]"; done
ffmpeg -v error -y "${I[@]}" -filter_complex "${C}xstack=inputs=$n:layout=${L%|}" .cache/sheet.jpg; "/c/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" tools/dev/tone.py $(for t in $1; do echo .cache/T$t.jpg; done)
