#!/bin/bash
# Bring my own viewer/three windows back behind everything if minimised (so the recorders see them), then drive the live app.
cd "$(dirname "$0")/../.."; for p in $(tr -dc 0-9 < recordings/logs/viewer.pid) $(tr -dc 0-9 < recordings/logs/three.pid); do powershell -NoProfile -ExecutionPolicy Bypass -File tools/capture/unminimise.ps1 -ProcId $p & done; wait
timeout 110 node tools/dev/shot.mjs "$@"
