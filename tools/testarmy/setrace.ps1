# setrace.ps1 -slot P|E -race <name> [-shot file]: choose the race of a slot, then autogenerate its army
param([string]$slot, [string]$race, [string]$shot, [switch]$noauto)
$t = 'C:\Users\vlady\Desktop\WH3_mod\tools'
$pos = @{ kislev=@(343,217); bretonnia=@(285,275); cathay=@(401,275); empire=@(343,333); dwarfs=@(343,403); highelves=@(285,461); woodelves=@(401,461);
  lizardmen=@(343,519); undead=@(561,217); vcoast=@(651,310); tomb=@(471,359); vcounts=@(602,388); darkelves=@(541,461); skaven=@(669,461); ogres=@(477,519);
  greenskins=@(605,519); norsca=@(771,294); khorne=@(853,260); daemons=@(935,294); nurgle=@(737,376); chaos=@(853,376); tzeentch=@(969,376); beastmen=@(771,461); slaanesh=@(853,492) }
if ($slot -eq 'P') { & "$t\game_click.ps1" -x 130 -y 200 -wait 1200 | Out-Null } else { & "$t\game_click.ps1" -x 120 -y 334 -wait 1200 | Out-Null }
& "$t\game_click.ps1" -x 317 -y 142 -wait 1500 | Out-Null
& "$t\game_click.ps1" -x $pos[$race][0] -y $pos[$race][1] -wait 2500 | Out-Null
if (-not $noauto) { & "$t\game_click.ps1" -x 1374 -y 129 -wait 2500 | Out-Null }
if ($shot) { & "$t\game_shot.ps1" $shot | Out-Null }
"$slot $race"
