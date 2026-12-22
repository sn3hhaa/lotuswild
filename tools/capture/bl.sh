#!/bin/bash
# bl.sh job.py  -> run a job in the live, recorded Blender and print its log
J=$(realpath "$1"); cd "$(dirname "$0")/../.."; mkdir -p blender/queue
powershell -NoProfile -ExecutionPolicy Bypass -File tools/capture/unminimise.ps1 -ProcId $(tr -d "\r\n" < recordings/logs/blender.pid)
R=blender/queue; n=$(date +%s%N); cp "$J" "$R/j$n.tmp"; mv "$R/j$n.tmp" "$R/j$n.py"
for i in $(seq 1 ${2:-230}); do [ -f "$R/j$n.log" ] && { cat "$R/j$n.log"; exit 0; }; sleep 0.5; done; echo "still running: j$n"
