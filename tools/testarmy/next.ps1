# next.ps1 -p <race> -e <race> [-arm]: from the skirmish setup screen: set both races, load, start, (arm all), fast speed
param([string]$p, [string]$e, [switch]$arm, [switch]$keep, [switch]$loading, [switch]$own, [int]$speedx = 1371)
$t = 'C:\Users\vlady\Desktop\WH3_mod\tools'; $s = $PSScriptRoot
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public class KB { [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
  public static void CtrlA() { keybd_event(0x11,0x1D,0,UIntPtr.Zero); System.Threading.Thread.Sleep(60); keybd_event(0x41,0x1E,0,UIntPtr.Zero);
    System.Threading.Thread.Sleep(60); keybd_event(0x41,0x1E,2,UIntPtr.Zero); System.Threading.Thread.Sleep(60); keybd_event(0x11,0x1D,2,UIntPtr.Zero); } }
'@
$LOG = 'C:\Program Files (x86)\Steam\steamapps\common\Total War WARHAMMER III\zz_test_deadly_onslaught_log.txt'
function LogSize { (Get-Item $LOG).Length }
function LogHas([long]$from, [string]$text) {   # does the log hold this text after byte 'from'
  $fs = New-Object System.IO.FileStream $LOG, 'Open', 'Read', 'ReadWrite'
  try { [void]$fs.Seek($from, 'Begin'); $rd = New-Object System.IO.StreamReader $fs
    while ($null -ne ($ln = $rd.ReadLine())) { if ($ln.Contains($text)) { return $true } }; return $false } finally { $fs.Close() }
}
if (-not $keep -and -not $loading) { & "$s\setrace.ps1" -slot P -race $p -noauto:$own -shot "$s\army_$p.png"; & "$s\setrace.ps1" -slot E -race $e }
$off = LogSize
function StillSetup { $n = 0; foreach ($q in @(640,772), @(655,789), @(800,772), @(815,789)) { $b = New-Object System.Drawing.Bitmap 1, 1; $g = [System.Drawing.Graphics]::FromImage($b)
  $S0 = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; $gh = $S0.Width * 9 / 16; $g.CopyFromScreen([int]($q[0] * $S0.Width / 1456), [int](($S0.Height - $gh) / 2 + $q[1] * $gh / 819), 0, 0, (New-Object System.Drawing.Size 1, 1)); $c = $b.GetPixel(0, 0); $g.Dispose(); $b.Dispose(); if ($c.R -gt 100 -and $c.R -gt 1.6 * $c.G) { $n++ } }; $n -ge 3 }
if (-not $loading) { for ($k = 0; $k -lt 4; $k++) { & "$t\game_click.ps1" -x 726 -y 781 -wait 5000 | Out-Null; if (-not (StillSetup)) { break }; "start press $($k + 1) did not take" } }
$ok = $false; for ($i = 0; $i -lt 70; $i++) { if (LogHas $off 'phase change seen: Deployment') { $ok = $true; break }; Start-Sleep -Milliseconds 700 }
"deployment screen: $ok after $i checks"
if (-not $ok) { & "$t\game_shot.ps1" "$s\fail.png" | Out-Null; exit 0 }
Start-Sleep 5
for ($i = 0; $i -lt 14; $i++) { & "$t\game_click.ps1" -x 727 -y 114 -wait 2500 | Out-Null; if (LogHas $off 'phase change seen: Deployed') { break } }
"fight started after $($i + 1) presses"
Start-Sleep 2
if ($arm) {
  & "$t\game_click.ps1" -x 200 -y 712 -wait 2500 | Out-Null
  [KB]::CtrlA(); Start-Sleep 2
  & "$t\game_click.ps1" -x 51 -y 804 -wait 1500 | Out-Null
  if ((LogHas $off ': now OFF') -and -not (LogHas $off ': now ON')) { "all were armed already: clicked again"; & "$t\game_click.ps1" -x 51 -y 804 -wait 1000 | Out-Null }
}
& "$t\game_shot.ps1" "$s\start.png" | Out-Null
& "$t\game_click.ps1" -x $speedx -y 16 -wait 300 | Out-Null
$f = 'C:\Program Files (x86)\Steam\steamapps\common\Total War WARHAMMER III\zz_test_deadly_onslaught_log.txt'
"armed: " + (Get-Content $f -Tail 4000 | Select-String 'AUTO (\S+) for unit \d+: now ON' | Measure-Object).Count
Get-Date -Format HH:mm:ss; exit 0
