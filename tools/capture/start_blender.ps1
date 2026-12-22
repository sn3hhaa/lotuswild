param([string]$File='')
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent; Set-Location $root
$a = @('--factory-startup','--window-geometry','0','0','1600','900'); if($File){$a += $File}; $a += '--python','blender\live_bridge.py'
$b = Start-Process 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -ArgumentList $a -PassThru
for($i=0;$i -lt 60;$i++){ Start-Sleep -Milliseconds 400; $b.Refresh(); if($b.MainWindowHandle -ne 0){break} }
Add-Type -Namespace B2 -Name W -MemberDefinition '[DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int hh,uint f);'
$h=$b.MainWindowHandle; [B2.W]::SetWindowPos($h,[IntPtr]1,0,0,0,0,0x13) | Out-Null
$r = Start-Process powershell -PassThru -WindowStyle Hidden -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File tools\capture\record_window.ps1 -Name blender -Hwnd $h"
"blender=$($b.Id) hwnd=$h rec=$($r.Id)" | Tee-Object -Append recordings\logs\pids.txt
Set-Content recordings\logs\blender.pid $b.Id
