# Restore a project-owned window (pid) if minimised, without taking focus, and keep it behind everything else.
param([int]$ProcId)
Add-Type -Namespace U -Name W -MemberDefinition '[DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c);[DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int hh,uint f);'
$h=(Get-Process -Id $ProcId -ErrorAction SilentlyContinue).MainWindowHandle
if($h -and [U.W]::IsIconic($h)){ [U.W]::ShowWindow($h,4)|Out-Null; [U.W]::SetWindowPos($h,[IntPtr]1,0,0,0,0,0x13)|Out-Null; Start-Sleep -Milliseconds 900; 'restored' }
