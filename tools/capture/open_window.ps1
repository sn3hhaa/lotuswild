param([Parameter(Mandatory)][string]$Url,[Parameter(Mandatory)][string]$Profile,[int]$X=0,[int]$Y=0,[int]$W=960,[int]$H=1000,[string]$Extra='')
# Opens a project-owned Chrome app window with its own throwaway profile, sends it to the back, prints pid + hwnd.
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$prof = Join-Path $root ".cache\$Profile"
$a = "--app=$Url --user-data-dir=`"$prof`" --window-position=$X,$Y --window-size=$W,$H --no-first-run --no-default-browser-check --disable-background-timer-throttling --disable-backgrounding-occluded-windows --disable-renderer-backgrounding --disable-features=CalculateNativeWinOcclusion,Translate --force_high_performance_gpu $Extra"
$p = Start-Process 'C:\Program Files\Google\Chrome\Application\chrome.exe' -ArgumentList $a -PassThru
for($i=0;$i -lt 40;$i++){ Start-Sleep -Milliseconds 400; $p.Refresh(); if($p.MainWindowHandle -ne 0){break} }
Add-Type -Namespace B -Name W -MemberDefinition '[DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int hh,uint f);'
[B.W]::SetWindowPos($p.MainWindowHandle,[IntPtr]1,0,0,0,0,0x13) | Out-Null
"pid=$($p.Id) hwnd=$($p.MainWindowHandle)"
