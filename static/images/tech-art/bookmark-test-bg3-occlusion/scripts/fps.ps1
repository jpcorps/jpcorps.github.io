# Runs each map alone in -game mode (1920x1080, vsync off), records a CSV profile and grabs the real game window
$root='C:\gfxtest\OcclusionCutout'; ${env:UE-LocalDataCachePath}='C:\gfxtest\DDC'
$cap=[scriptblock]::Create((Get-Content -Raw "$root\Scripts\capture_window.ps1"))
foreach($m in 'Opaque','Hard','Dither'){
  Get-ChildItem "$root\Saved\Profiling\CSV" -Filter *.csv -ErrorAction SilentlyContinue | Remove-Item
  $a="$root\OcclusionCutout.uproject /Game/Cutout/Map_$m -game -windowed -ResX=1920 -ResY=1080 -ForceRes -novsync -nosplash -unattended -csvGpuStats -csvCaptureFrames=2500 `"-ExecCmds=r.VSync 0,t.MaxFPS 0,r.ScreenPercentage 100,DisableAllScreenMessages`" -abslog=$root\fps_$m.log"
  $p=Start-Process 'C:\Program Files\Epic Games\UE_5.2\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList $a -PassThru
  $t=Get-Date; $done=$false
  while(-not $done -and -not $p.HasExited -and ((Get-Date)-$t).TotalSeconds -lt 75){ Start-Sleep 1; $done=[bool](Select-String -Path "$root\fps_$m.log" -Pattern 'Capture Ended|Capture finished|Capture Stop' -Quiet -ErrorAction SilentlyContinue) }
  Start-Sleep 1
  "$m done=$done exited=$($p.HasExited) sec=$([int]((Get-Date)-$t).TotalSeconds)"
  if(-not $p.HasExited){ & $cap -Out "$root\Shots\game_$m" -TargetPid $p.Id; [void]$p.CloseMainWindow(); if(-not $p.WaitForExit(8000)){ Stop-Process -Id $p.Id } }
  Copy-Item "$root\Saved\Profiling\CSV\*.csv" "$root\Perf\fps_$m.csv"
}
