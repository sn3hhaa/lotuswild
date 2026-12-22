# Records ONE window (by handle) to crash-safe 10 minute MKV segments named by wall-clock time.
# Usage: record_window.ps1 -Name claude -Hwnd 132960     Stop: create recordings/logs/<Name>.stop
param([Parameter(Mandatory)][string]$Name,[Parameter(Mandatory)][long]$Hwnd,[int]$Fps=5,[int]$W=1600,[int]$H=900)
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$out  = Join-Path $root "recordings\development\$Name"
$log  = Join-Path $root "recordings\logs\$Name.log"
$stop = Join-Path $root "recordings\logs\$Name.stop"
Remove-Item $stop -ErrorAction SilentlyContinue
Add-Type -Namespace W -Name U -MemberDefinition '[DllImport("user32.dll")] public static extern bool IsWindow(IntPtr h);'
$filter = "gfxcapture=hwnd=${Hwnd}:max_framerate=${Fps}:capture_cursor=1:resize_mode=scale_aspect,hwdownload,format=bgra,fps=${Fps},scale=${W}:${H}:force_original_aspect_ratio=decrease,pad=${W}:${H}:(ow-iw)/2:(oh-ih)/2:color=0x101412,format=yuv420p"
while (-not (Test-Path $stop) -and [W.U]::IsWindow([IntPtr]$Hwnd)) {
  $psi = New-Object Diagnostics.ProcessStartInfo 'ffmpeg'
  $psi.Arguments = "-hide_banner -loglevel warning -y -filter_complex `"$filter`" -c:v h264_nvenc -preset p4 -rc vbr -cq 25 -b:v 0 -g 25 -f segment -segment_time 600 -reset_timestamps 1 -strftime 1 `"$out\${Name}_%Y%m%d_%H%M%S.mkv`""
  $psi.UseShellExecute=$false; $psi.RedirectStandardInput=$true; $psi.RedirectStandardError=$true; $psi.CreateNoWindow=$true
  $p=[Diagnostics.Process]::Start($psi)
  "$(Get-Date -Format o) START ffmpeg pid=$($p.Id) hwnd=$Hwnd" | Add-Content $log
  $err=$p.StandardError.ReadToEndAsync()
  while(-not $p.HasExited){ Start-Sleep -Milliseconds 500; if(Test-Path $stop){ $p.StandardInput.Write('q'); $p.WaitForExit(8000)|Out-Null; if(-not $p.HasExited){$p.Kill()} } }
  "$(Get-Date -Format o) EXIT code=$($p.ExitCode) $($err.Result)" | Add-Content $log
  Start-Sleep 1
}
"$(Get-Date -Format o) RECORDER DONE" | Add-Content $log
