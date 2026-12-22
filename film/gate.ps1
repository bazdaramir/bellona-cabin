# Wait until the machine has room for a render: gate.ps1 <free GB> <max minutes, 0 = no limit> [lock]
# Other programs are never touched. With "lock", also wait while the file named in RENDER_LOCK exists (another program's long render).
param([double]$need = 5, [int]$max = 45, [string]$lock = "")
$t0 = Get-Date; $quiet = $t0
$file = if ($lock -and $lock -ne "lock") { $lock } elseif ($env:RENDER_LOCK) { $env:RENDER_LOCK } else { "" }
while ($true) {
  $free = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
  $other = @(Get-CimInstance Win32_Process -Filter "Name='blender.exe'" | Where-Object { $_.CommandLine -match ' -b ' -and $_.CommandLine -notmatch 'collide.py|points.py|memory.py' }).Count
  if ($other -gt 0) { $quiet = Get-Date }
  $held = $false
  if ($file -and (Test-Path -LiteralPath $file)) { $age = ((Get-Date) - (Get-Item -LiteralPath $file).LastWriteTime).TotalHours; $held = $age -lt 24 -and ((Get-Date) - $quiet).TotalMinutes -lt 10 }
  $m = ((Get-Date) - $t0).TotalMinutes
  if (($free -ge $need -and $other -eq 0 -and -not $held) -or ($max -gt 0 -and $m -ge $max)) { "GATE {0:n1} GB free, {1} other renders, waited {2:n1} min" -f $free, $other, $m; break }
  Start-Sleep 5
}
