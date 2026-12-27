# Captures only windows of the UnrealEditor started with -abslog ...\<Tag>.log. Input is posted to that window only (no real mouse/keyboard).
param([string]$Tag,[string]$Out,[string]$Title,[int]$W=2560,[int]$Hgt=1400,[int]$Wheel=14,[double]$FX=0.62,[double]$ZX=0,[double]$ZY=0,[int]$ZN=6)
Add-Type -ReferencedAssemblies System.Drawing @"
using System;using System.Text;using System.Drawing;using System.Collections.Generic;using System.Runtime.InteropServices;
public class G{ public delegate bool CB(IntPtr h,IntPtr l); public struct R{public int L,T,Rt,B;}
[DllImport("user32.dll")] static extern bool EnumWindows(CB c,IntPtr l);[DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);
[DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h,out R r);
[DllImport("user32.dll")] static extern bool PrintWindow(IntPtr h,IntPtr dc,uint f);[DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
[DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int g,uint f);[DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h,uint m,IntPtr w,IntPtr l);
[DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h,StringBuilder s,int n);
public static string T(IntPtr h){var s=new StringBuilder(200);GetWindowText(h,s,200);return s.ToString();}
public static IntPtr Find(uint pid,string t){IntPtr best=IntPtr.Zero;int area=0;EnumWindows((h,l)=>{uint p;GetWindowThreadProcessId(h,out p);if(p==pid&&IsWindowVisible(h)&&T(h).Contains(t)){R r;GetWindowRect(h,out r);int a=(r.Rt-r.L)*(r.B-r.T);if(a>area){area=a;best=h;}}return true;},IntPtr.Zero);return best;}
public static void Shot(IntPtr h,string o){R r;GetWindowRect(h,out r);using(var b=new Bitmap(r.Rt-r.L,r.B-r.T)){using(var x=Graphics.FromImage(b)){var d=x.GetHdc();PrintWindow(h,d,2);x.ReleaseHdc(d);}b.Save(o);}}
public static IntPtr LP(int x,int y){return (IntPtr)((y<<16)|(x&0xffff));} }
"@
[void][G]::SetProcessDPIAware()
$log="C:\gfxtest\MaterialCleanup\Logs\$Tag.log"; $t=(Get-Date).AddSeconds(100)
while((Get-Date) -lt $t){ if((Test-Path $log) -and (Select-String -Path $log -Pattern 'GRAPH OPEN' -Quiet)){break}; Start-Sleep 1 }
$p=(Get-CimInstance Win32_Process -Filter "Name='UnrealEditor.exe'" | Where-Object {$_.CommandLine -match "Logs/$Tag\.log"}).ProcessId
if(-not $p){"no process"; exit 1}
Start-Sleep 8; $h=[G]::Find([uint32]$p,$Title); if($h -eq [IntPtr]::Zero){"window not found: $Title"; exit 1}; [void][G]::SetWindowPos($h,[IntPtr]::Zero,40,10,$W,$Hgt,0x14); Start-Sleep 3
[G]::Shot($h,"${Out}_open.png")
$cx=[int]($W*$FX);$cy=[int]($Hgt*0.55)
$r=New-Object G+R; [void][G]::GetWindowRect($h,[ref]$r)
for($k=0;$k -lt $Wheel;$k++){ [void][G]::PostMessage($h,0x20A,[IntPtr][long]0xFF880000,[G]::LP($r.L+$cx,$r.T+$cy)); Start-Sleep -Milliseconds 150 }
Start-Sleep 3
[G]::Shot($h,"${Out}_fit.png"); if($ZX -gt 0){ $px=[int]($W*$ZX);$py=[int]($Hgt*$ZY); for($k=0;$k -lt $ZN;$k++){ [void][G]::PostMessage($h,0x20A,[IntPtr][long]0x00780000,[G]::LP($r.L+$px,$r.T+$py)); Start-Sleep -Milliseconds 150 }; Start-Sleep 2; [G]::Shot($h,"${Out}_zoom.png") }
"captured pid $p"
