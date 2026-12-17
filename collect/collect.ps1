param([switch]$NoPush)
# Daily collector: reads platform pages through Aside (read-only), saves raw text, rebuilds metrics + dashboard data, commits.
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$c = Join-Path $root 'collect'
$log = Join-Path $c 'collect_log.txt'
$date = Get-Date -Format 'yyyy-MM-dd'
$raw = Join-Path $root "data\raw\$date.jsonl"
function Write-Log($m) { Add-Content -Path $log -Value ("{0} {1}" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $m) -Encoding UTF8 }

# Share the mutex the other Aside jobs use, so two jobs never drive the browser at once.
$mutex = New-Object System.Threading.Mutex($false, 'Local\InstaQueuePost')
# 120 min: on 12/17 the 30-min limit skipped two runs while posting jobs held Aside. Abandoned = previous owner was killed, so we own it.
try { $got = $mutex.WaitOne([TimeSpan]::FromMinutes(120)) } catch [System.Threading.AbandonedMutexException] { $got = $true }
if (-not $got) { Write-Log 'mutex timeout, skipped'; exit 1 }
try {
  Write-Log 'start'
  $groups = (Get-Content (Join-Path $c 'targets.json') -Raw -Encoding UTF8 | ConvertFrom-Json).groups
  $lines = @()
  $gi = 0
  foreach ($g in $groups) {
    $gi++
    $tmp = Join-Path $env:TEMP "novel_dash_group.json"
    (@{ targets = $g } | ConvertTo-Json -Depth 5 -Compress) | Out-File -FilePath $tmp -Encoding utf8
    $got = @()
    for ($try = 1; $try -le 3 -and $got.Count -eq 0; $try++) {
      $o = & (Join-Path $c 'run_aside_files.ps1') -JsFile (Join-Path $c 'fetch.js') -DataFile $tmp 2>&1 | Out-String
      $got = @(($o -split "`r?`n") | Where-Object { $_ -like '@@T *' })
      if ($got.Count -eq 0) { Write-Log "group $gi try $try empty: $($o.Substring(0, [Math]::Min(200, $o.Length)) -replace '\s+', ' ')" }
    }
    $lines += $got
  }
  $lines | ForEach-Object { $_.Substring(4) } | Out-File -FilePath $raw -Encoding utf8
  Write-Log "fetched $($lines.Count) pages"
  $b = & python -X utf8 (Join-Path $c 'build.py') $date 2>&1 | Out-String
  Write-Log ("build: " + ($b -replace '\s+', ' '))
  Push-Location $root
  git add -A | Out-Null
  git commit -q -m "data: daily collect $date" | Out-Null
  if (-not $NoPush -and (git remote)) { git push -q 2>&1 | Out-Null; Write-Log 'pushed' }
  Pop-Location
  Write-Log 'done'
} finally { $mutex.ReleaseMutex() }
