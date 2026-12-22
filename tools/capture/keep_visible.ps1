# Windows stops drawing minimised windows, which would blank the recording. Every 3 s, reopen ONLY this project's windows behind everything else, never taking focus.
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent; $L = "$root\recordings\logs"
Add-Type -Namespace KV -Name W -MemberDefinition '[DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c);[DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int hh,uint f);'
while (-not (Test-Path "$L\all.stop")) {
  foreach ($f in 'blender.pid','three.pid','viewer.pid') { $t = (Get-Content "$L\$f" -Raw -ErrorAction SilentlyContinue) -replace '[^0-9]',''; if (-not $t) { continue }
    $p = Get-Process -Id ([int]$t) -ErrorAction SilentlyContinue; if (-not $p -or $p.ProcessName -notin 'chrome','blender') { continue }; $h = $p.MainWindowHandle
    if ($h -ne [IntPtr]::Zero -and [KV.W]::IsIconic($h)) { [KV.W]::ShowWindow($h,4)|Out-Null; [KV.W]::SetWindowPos($h,[IntPtr]1,0,0,0,0,0x13)|Out-Null; "$(Get-Date -Format o) reopened $f" | Add-Content "$L\keep_visible.log" } }
  Start-Sleep 3 }
