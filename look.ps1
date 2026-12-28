# what this computer is, which sizes its screen can take, and a picture of the desktop
$ErrorActionPreference = 'Continue'; New-Item -ItemType Directory -Force out | Out-Null
Get-ComputerInfo OsName, OsVersion, CsTotalPhysicalMemory, CsProcessors, CsNumberOfLogicalProcessors | Format-List
query session; Get-Command ffmpeg, winget, choco, python -ErrorAction SilentlyContinue | Select-Object Name, Source | Format-Table -AutoSize
Add-Type @"
using System; using System.Runtime.InteropServices; using System.Collections.Generic;
public class Scr {
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Ansi)] public struct D { [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string n; public short a,b,c,d; public int e; public int x,y,o,f; public short g,h,i,j,k; [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string m; public short l; public int bpp,w,h2,fl,hz,p1,p2,p3,p4,p5,p6,p7,p8; }
  [DllImport("user32.dll")] public static extern bool EnumDisplaySettings(string d, int i, ref D m);
  [DllImport("user32.dll")] public static extern int ChangeDisplaySettings(ref D m, int f);
  public static string All() { var s = new SortedSet<string>(); var m = new D(); m.c = (short)Marshal.SizeOf(typeof(D)); for (int i = 0; EnumDisplaySettings(null, i, ref m); i++) s.Add(m.w + "x" + m.h2); return string.Join(" ", s); }
  public static string Set(int w, int h) { var m = new D(); m.c = (short)Marshal.SizeOf(typeof(D)); EnumDisplaySettings(null, -1, ref m); var was = m.w + "x" + m.h2; m.w = w; m.h2 = h; m.e = 0; m.e = 0x180000; return was + " -> " + ChangeDisplaySettings(ref m, 0); }
}
"@
"sizes: " + [Scr]::All(); [Scr]::Set(1920, 1080)
Start-Sleep 2
Start-Process msedge 'https://ollama.com/download/windows' -ErrorAction SilentlyContinue; Start-Sleep 12
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; "screen: $($b.Width)x$($b.Height)"
$p = New-Object System.Drawing.Bitmap $b.Width, $b.Height; $g = [System.Drawing.Graphics]::FromImage($p); $g.CopyFromScreen(0, 0, 0, 0, $p.Size); $p.Save("$PWD\out\desk.png")
Get-Process | Where-Object MainWindowTitle | Select-Object ProcessName, MainWindowTitle | Format-Table -AutoSize
