param([string]$Proc='claude')
Add-Type @"
using System;using System.Text;using System.Collections.Generic;using System.Runtime.InteropServices;
public class WL{ delegate bool P(IntPtr h,IntPtr l);
[DllImport("user32.dll")] static extern bool EnumWindows(P p,IntPtr l);
[DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
[DllImport("user32.dll")] static extern bool IsIconic(IntPtr h);
[DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h,StringBuilder s,int n);
[DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);
[StructLayout(LayoutKind.Sequential)] public struct R{public int L,T,Rt,B;}
[DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h,out R r);
public static List<string> L(HashSet<uint> pids){ var o=new List<string>(); EnumWindows((h,l)=>{ uint p; GetWindowThreadProcessId(h,out p); if(pids.Contains(p)&&IsWindowVisible(h)){ var s=new StringBuilder(300);GetWindowText(h,s,300);R r;GetWindowRect(h,out r); if(s.Length>0) o.Add(h+" pid="+p+" min="+IsIconic(h)+" "+(r.Rt-r.L)+"x"+(r.B-r.T)+"@"+r.L+","+r.T+" | "+s);} return true;},IntPtr.Zero); return o;}}
"@
$ids=New-Object 'System.Collections.Generic.HashSet[uint32]'; Get-Process $Proc -ErrorAction SilentlyContinue | % { [void]$ids.Add([uint32]$_.Id) }
[WL]::L($ids)
