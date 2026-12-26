# Saves only the windows that belong to the UnrealEditor process running graph.py
param([string]$Out,[int]$TargetPid=0)
$procId=$TargetPid; if(-not $procId){$procId=(Get-CimInstance Win32_Process -Filter "Name='UnrealEditor.exe'" | Where-Object CommandLine -match 'graph\.py').ProcessId}
Add-Type -ReferencedAssemblies System.Drawing @"
using System;using System.Text;using System.Drawing;using System.Runtime.InteropServices;
public class W{ public delegate bool CB(IntPtr h,IntPtr l); public struct R{public int L,T,Rt,B;}
[DllImport("user32.dll")] static extern bool EnumWindows(CB c,IntPtr l);[DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);
[DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);[DllImport("user32.dll")] static extern bool GetWindowRect(IntPtr h,out R r);
[DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h,StringBuilder s,int n);[DllImport("user32.dll")] static extern bool PrintWindow(IntPtr h,IntPtr dc,uint f);
[DllImport("user32.dll")] static extern bool SetProcessDPIAware();
public static void Go(uint pid,string o){ SetProcessDPIAware(); int i=0; EnumWindows((h,l)=>{uint p;GetWindowThreadProcessId(h,out p); if(p==pid&&IsWindowVisible(h)){R r;GetWindowRect(h,out r);int w=r.Rt-r.L,g=r.B-r.T; if(w>300&&g>200){var s=new StringBuilder(200);GetWindowText(h,s,200);using(var b=new Bitmap(w,g)){using(var x=Graphics.FromImage(b)){var d=x.GetHdc();PrintWindow(h,d,2);x.ReleaseHdc(d);} b.Save(o+"_"+i+".png");} Console.WriteLine(i+" "+w+"x"+g+" "+s);i++;}}return true;},IntPtr.Zero);}}
"@
[W]::Go([uint32]$procId,$Out)
