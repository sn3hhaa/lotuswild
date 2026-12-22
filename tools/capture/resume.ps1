# Restarts this project's servers, windows, recorders and watcher after a pause. Touches nothing it did not start.
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent; Set-Location $root; $L='recordings\logs'
$t = (Get-Content recordings\logs\transcript_path.txt -Raw).Trim()
$v = Start-Process node -PassThru -WindowStyle Hidden -ArgumentList 'node_modules/vite/bin/vite.js --port 5847 --strictPort --host 127.0.0.1' -RedirectStandardOutput .cache\vite.log -RedirectStandardError .cache\vite.err
$n = Start-Process node -PassThru -WindowStyle Hidden -ArgumentList "tools\capture\session_viewer.mjs `"$t`" 4401" -RedirectStandardOutput .cache\viewer.log -RedirectStandardError .cache\viewer.err
"vite=$($v.Id) viewersrv=$($n.Id)" | Add-Content $L\pids.txt -Encoding utf8
for($i=0;$i -lt 40;$i++){ Start-Sleep -Milliseconds 500; $ok = (Get-NetTCPConnection -LocalPort 5847 -State Listen -EA SilentlyContinue) -and (Get-NetTCPConnection -LocalPort 4401 -State Listen -EA SilentlyContinue); if($ok){break} }
$w = & .\tools\capture\open_window.ps1 -Url 'http://127.0.0.1:4401/' -Profile viewer -X 0 -Y 0 -W 768 -H 800
$h=($w -split 'hwnd=')[1]; $p=(($w -split ' ')[0] -split '=')[1]; Set-Content $L\viewer.pid $p
$r = Start-Process powershell -PassThru -WindowStyle Hidden -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File tools\capture\record_window.ps1 -Name transcript -Hwnd $h"
"viewer $w rec=$($r.Id)"
& .\tools\capture\start_three_window.ps1
& .\tools\capture\start_blender.ps1 -File 'blender\lotuswild.blend'
$c = Start-Process powershell -PassThru -WindowStyle Hidden -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File tools\capture\watch_claude.ps1'
$k = Start-Process powershell -PassThru -WindowStyle Hidden -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File tools\capture\keep_visible.ps1'
"watch_claude=$($c.Id) keep_visible=$($k.Id)" | Tee-Object -Append $L\pids.txt
