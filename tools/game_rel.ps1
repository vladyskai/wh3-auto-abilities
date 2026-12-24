# game_rel.ps1: like game_mouse.ps1, but it walks from where the cursor IS (no trip to the screen corner, which
# makes the battle camera pan). Use game_click.ps1 once first, so that the game's cursor and the Windows cursor agree.
# x, y are read off a 1456 x 819 screenshot.
#   game_rel.ps1 -x 700 -y 400 [-click | -double | -right]
param([int]$x, [int]$y, [switch]$click, [switch]$double, [switch]$right, [int]$wait = 500)
Add-Type @"
using System; using System.Runtime.InteropServices;
public class GR {
  [StructLayout(LayoutKind.Sequential)] public struct MI { public int dx, dy; public uint data, flags, time; public IntPtr extra; }
  [StructLayout(LayoutKind.Sequential)] public struct IN { public uint type; public MI mi; }
  [DllImport("user32.dll", SetLastError=true)] public static extern uint SendInput(uint n, IN[] i, int size);
  [DllImport("user32.dll")] public static extern bool GetCursorPos(out POINT p);
  public struct POINT { public int X, Y; }
  public static void Send(int dx, int dy, uint flags) {
    var a = new IN[1]; a[0].type = 0; a[0].mi.dx = dx; a[0].mi.dy = dy; a[0].mi.flags = flags;
    SendInput(1, a, Marshal.SizeOf(typeof(IN)));
  }
}
"@
$tx = [int][math]::Round($x * 1600 / 1456); $ty = [int][math]::Round($y * 900 / 819)
$p = New-Object GR+POINT; [void][GR]::GetCursorPos([ref]$p)
$dx = $tx - $p.X; $dy = $ty - $p.Y; $gx = 0; $gy = 0
for ($i = 1; $i -le 20; $i++) {
  $nx = [int][math]::Round($dx * $i / 20); $ny = [int][math]::Round($dy * $i / 20)
  [GR]::Send($nx - $gx, $ny - $gy, 1); $gx = $nx; $gy = $ny; Start-Sleep -Milliseconds 12
}
Start-Sleep -Milliseconds 300
if ($click) { [GR]::Send(0, 0, 2); Start-Sleep -Milliseconds 120; [GR]::Send(0, 0, 4) }
if ($double) { foreach ($k in 1, 2) { [GR]::Send(0, 0, 2); Start-Sleep -Milliseconds 60; [GR]::Send(0, 0, 4); Start-Sleep -Milliseconds 90 } }
if ($right) { [GR]::Send(0, 0, 8); Start-Sleep -Milliseconds 120; [GR]::Send(0, 0, 16) }
[void][GR]::GetCursorPos([ref]$p); "cursor $($p.X),$($p.Y)"
Start-Sleep -Milliseconds $wait
