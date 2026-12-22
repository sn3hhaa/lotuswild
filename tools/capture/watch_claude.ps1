# Records a Claude app window ONLY while its title is this project's session ("Lotuswild ..."). Any other session is never captured.
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$master = Join-Path $root 'recordings\logs\all.stop'
while(-not (Test-Path $master)){
  $w = & "$PSScriptRoot\list_windows.ps1" -Proc claude | ? { $_ -match '\| Lotuswild' -and $_ -match 'min=False' } | Select-Object -First 1
  if($w){ $h=[long]($w -split ' ')[0]
    $job = Start-Process powershell -PassThru -WindowStyle Hidden -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSScriptRoot\record_window.ps1`" -Name claude -Hwnd $h"
    while(-not $job.HasExited){ Start-Sleep -Milliseconds 700
      $ok = & "$PSScriptRoot\list_windows.ps1" -Proc claude | ? { $_.StartsWith("$h ") -and $_ -match '\| Lotuswild' }
      if(-not $ok -or (Test-Path $master)){ New-Item -Force (Join-Path $root 'recordings\logs\claude.stop') | Out-Null; $job.WaitForExit(12000) | Out-Null; break } } }
  Start-Sleep 2 }
