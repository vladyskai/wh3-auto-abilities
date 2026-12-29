# dispmode.ps1 -w 2560 -h 1440 : temporary display mode (CDS_FULLSCREEN: nothing is saved). -reset: Windows' saved mode
param([int]$w = 2560, [int]$h = 1440, [switch]$reset)
Add-Type @"
using System; using System.Runtime.InteropServices;
public class DMode { [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Ansi)] public struct M { [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string n; public short a,b,c,d; public int fields; public int px,py,o,fo; public short col,dup,yr,tt,coll; [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string f; public short lp; public int bpp,w,h,fl,hz,i1,i2,i3,i4,i5,i6,i7,i8; }
 [DllImport("user32.dll", CharSet=CharSet.Ansi)] public static extern bool EnumDisplaySettingsA(string d, int m, ref M x);
 [DllImport("user32.dll", CharSet=CharSet.Ansi)] public static extern int ChangeDisplaySettingsA(ref M x, uint f);
 [DllImport("user32.dll", EntryPoint="ChangeDisplaySettingsA")] public static extern int Reset(IntPtr x, uint f);
 public static string Set(int w, int h) { M best = new M(); int hz = 0; for (int i = 0; ; i++) { M x = new M(); x.c = (short)Marshal.SizeOf(typeof(M)); if (!EnumDisplaySettingsA(null, i, ref x)) break; if (x.w == w && x.h == h && x.bpp == 32 && x.hz > hz) { hz = x.hz; best = x; } }
   if (hz == 0) return "no such mode"; return "mode " + w + "x" + h + "@" + hz + " result " + ChangeDisplaySettingsA(ref best, 4); } }
"@
if ($reset) { "reset " + [DMode]::Reset([IntPtr]::Zero, 0) } else { [DMode]::Set($w, $h) }
