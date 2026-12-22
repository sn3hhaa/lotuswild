Set-Location (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent)
$w = & .\tools\capture\open_window.ps1 -Url 'http://127.0.0.1:5847/?fps=12' -Profile three -X 0 -Y 0 -W 1296 -H 768 -Extra '--remote-debugging-port=9477 --autoplay-policy=no-user-gesture-required --hide-crash-restore-bubble'
$h=($w -split 'hwnd=')[1]; $p=(($w -split ' ')[0] -split '=')[1]
$r = Start-Process powershell -PassThru -WindowStyle Hidden -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File tools\capture\record_window.ps1 -Name threejs -Hwnd $h"
Set-Content recordings\logs\three.pid $p
"three $w rec=$($r.Id)" | Tee-Object -Append recordings\logs\pids.txt
