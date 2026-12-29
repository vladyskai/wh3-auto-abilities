# campaign.ps1 -list "p:e:arm,p:e:hold,..." -until HH:mm : play battles one after the other from the end-of-battle panel or the setup screen
param([string]$list, [string]$until = '17:50', [int]$cap = 480, [switch]$resume, [switch]$own)
$t = 'C:\Users\vlady\Desktop\WH3_mod\tools'; $s = $PSScriptRoot
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type @'
using System; using System.Runtime.InteropServices;
public class KC { [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
  public static void CtrlA() { keybd_event(0x11,0x1D,0,UIntPtr.Zero); System.Threading.Thread.Sleep(60); keybd_event(0x41,0x1E,0,UIntPtr.Zero);
    System.Threading.Thread.Sleep(60); keybd_event(0x41,0x1E,2,UIntPtr.Zero); System.Threading.Thread.Sleep(60); keybd_event(0x11,0x1D,2,UIntPtr.Zero); } }
'@
function Px($x, $y) { $b = New-Object System.Drawing.Bitmap 1, 1; $g = [System.Drawing.Graphics]::FromImage($b)   # frame 1456 x 819
  $S0 = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; $gh = $S0.Width * 9 / 16   # the game's 16:9 picture, black bars above and below on a taller screen
  $g.CopyFromScreen([int]($x * $S0.Width / 1456), [int](($S0.Height - $gh) / 2 + $y * $gh / 819), 0, 0, (New-Object System.Drawing.Size 1, 1)); $c = $b.GetPixel(0, 0); $g.Dispose(); $b.Dispose(); $c }
$LOG = 'C:\Program Files (x86)\Steam\steamapps\common\Total War WARHAMMER III\zz_test_deadly_onslaught_log.txt'
function LogSize { (Get-Item $LOG).Length }
function LogHas([long]$from, [string]$text) {   # does the log hold this text after byte 'from'
  $fs = New-Object System.IO.FileStream $LOG, 'Open', 'Read', 'ReadWrite'
  try { [void]$fs.Seek($from, 'Begin'); $rd = New-Object System.IO.StreamReader $fs
    while ($null -ne ($ln = $rd.ReadLine())) { if ($ln.Contains($text)) { return $true } }; return $false } finally { $fs.Close() }
}
function Green($pts) { $n = 0; foreach ($q in $pts) { $c = Px $q[0] $q[1]; if ($c.G -gt 45 -and $c.G -gt 1.35 * $c.R -and $c.G -gt 1.2 * $c.B) { $n++ } }; $n -ge ($pts.Count - 1) }
function EndPanel { LogHas $script:off 'phase change seen: Complete' }
function SetupScreen { $n = 0; foreach ($q in @(640,772), @(655,789), @(800,772), @(815,789)) { $c = Px $q[0] $q[1]; if ($c.R -gt 100 -and $c.R -gt 1.6 * $c.G) { $n++ } }; $n -ge 3 }
function Shot($n) { & "$t\game_shot.ps1" "$s\$n.png" | Out-Null }
function Click($x, $y, $w) { & "$t\game_click.ps1" -x $x -y $y -wait $w | Out-Null }
function March {   # right-click the red dot nearest the middle of the green ones on the minimap
  $S0 = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; $k = $S0.Width / 1600; $oy = ($S0.Height - $S0.Width * 9 / 16) / 2
  $w = [int](140 * $k); $h = [int](137 * $k); $b = New-Object System.Drawing.Bitmap $w, $h; $g = [System.Drawing.Graphics]::FromImage($b)
  $g.CopyFromScreen([int](1458 * $k), [int]($oy + 40 * $k), 0, 0, (New-Object System.Drawing.Size $w, $h)); $r = @(); $gx = 0; $gy = 0; $gn = 0
  for ($y = 2; $y -lt $h - 2; $y += 2) { for ($x = 2; $x -lt $w - 2; $x += 2) { $c = $b.GetPixel($x, $y)
      if ($c.R -gt 170 -and $c.G -lt 60 -and $c.B -lt 60) { $r += , @($x, $y) } elseif ($c.G -gt 180 -and $c.B -lt 90 -and $c.R -gt 100) { $gx += $x; $gy += $y; $gn++ } } }
  $g.Dispose(); $b.Dispose(); if ($r.Count -eq 0 -or $gn -eq 0) { return }
  $gx /= $gn; $gy /= $gn; $best = $null; $bd = 1e9; foreach ($q in $r) { $d = [math]::Pow($q[0] - $gx, 2) + [math]::Pow($q[1] - $gy, 2); if ($d -lt $bd) { $bd = $d; $best = $q } }
  & "$t\game_click.ps1" -x ([int]((1458 + $best[0] / $k) * 1456 / 1600)) -y ([int]((40 + $best[1] / $k) * 819 / 900)) -right -wait 300 | Out-Null
}
$n = 0; $script:off = [long]1250530578
foreach ($it in $list.Split(',')) {
  $p, $e, $mode = $it.Split(':'); $n++
  if ((Get-Date) -gt [datetime]$until) { "time is up before $it"; break }
  if (-not (Get-Process Warhammer3 -ErrorAction SilentlyContinue)) { "GAME NOT RUNNING before $it"; break }
  if ($resume -and $n -eq 1) { $script:off = LogSize } else {
  for ($i = 0; $i -lt 30 -and -not (SetupScreen); $i++) {
    if ([System.Windows.Forms.Screen]::PrimaryScreen.Bounds.Width -lt 1400) { & "$t\game_click.ps1" -front -wait 4000 | Out-Null; continue }
    if ($i % 3 -eq 0) { Click 730 513 4500 } elseif ($i % 3 -eq 1) { Click 726 724 4500 } else { Click 727 63 3000 }
  }
  if (-not (SetupScreen)) { Shot 'fail'; "no setup screen before $it"; break }
  $script:off = LogSize
  if ($mode -eq 'arm') { $o = & "$s\next.ps1" -p $p -e $e -arm -own:$own } else { $o = & "$s\next.ps1" -p $p -e $e }; $o
  if (($o -join ' ') -match 'deployment screen: False') { "battle did not start, stopping"; break }
  }
  $t0 = Get-Date; $last = $t0.AddSeconds(-22); $fast = $false; $done = $false
  while (((Get-Date) - $t0).TotalSeconds -lt $cap) {
    Start-Sleep 3
    if (EndPanel) { $done = $true; Start-Sleep 5; break }
    if (-not (Get-Process Warhammer3 -ErrorAction SilentlyContinue)) { "GAME STOPPED during $it"; exit 0 }
    if (LogHas $script:off 'phase change seen: VictoryCountdown') { Click 727 63 3000; if (EndPanel) { $done = $true; Start-Sleep 4; break }; continue }
    $el = ((Get-Date) - $t0).TotalSeconds
    if (((Get-Date) - $last).TotalSeconds -gt 45) { $last = Get-Date; if (EndPanel) { $done = $true; break }; [KC]::CtrlA(); Start-Sleep -Milliseconds 500; March; Shot ("play_" + $n) }
    if (-not $fast -and $el -gt 60) { $fast = $true; if (EndPanel) { $done = $true; break }; Click 1399 16 200 }
  }
  Shot ("end_" + $n + "_" + $p)
  "{0} {1} v {2} ({3}) finished={4} after {5:n0} s" -f (Get-Date -Format HH:mm:ss), $p, $e, $mode, $done, ((Get-Date) - $t0).TotalSeconds
  if (-not $done) { break }
}
"campaign over"; exit 0
