param(
  [Parameter(Mandatory)][string]$JsFile,
  [string]$DataFile = '',
  [string[]]$Files = @()
)
# Runs a JS file in the Aside REPL. Files are copied into the per-call session dir (REPL fs and
# setInputFiles only see that dir). The JS gets WD (session dir) and DATA (parsed DataFile or {}).
# The JS source travels as base64 so PowerShell cannot strip its double quotes.
$aside = 'C:\Users\RR\AppData\Local\Aside\CLI\current\aside.exe'
$src = [IO.File]::ReadAllText($JsFile, [Text.Encoding]::UTF8)
$b64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($src))
$code = "const WD = (typeof pwd === 'function') ? await pwd() : pwd; console.log('@@PWD ' + WD); let __ready = false; for (let i = 0; i < 60 && !__ready; i++) { await sleep(500); try { await fs.access(path.join(WD, '__go.txt')); __ready = true; } catch (e) {} } if (!__ready) { console.log('files not delivered'); throw new Error('files not delivered'); } let DATA = {}; try { DATA = JSON.parse((await fs.readFile(path.join(WD, '__data.json'), 'utf8')).replace(String.fromCharCode(65279), '')); } catch (e) {} const __src = Buffer.from('$b64', 'base64').toString('utf8'); await eval('(async () => {' + __src + '\n})()');"
$tmp = [IO.Path]::GetTempFileName()
$acctNum = '0'
if ($env:ASIDE_ACCOUNT) { $acctNum = $env:ASIDE_ACCOUNT }
$sessRoot = "C:\Users\RR\.aside\u\$acctNum\sessions"
if (-not (Test-Path $sessRoot)) { New-Item -ItemType Directory -Force $sessRoot | Out-Null }
$known = @(Get-ChildItem $sessRoot -Directory | ForEach-Object FullName)
$start = (Get-Date).AddSeconds(-2)
$replArgs = @('repl')
if ($env:ASIDE_ACCOUNT) { $replArgs += @('--account', "u$acctNum") }
$p = Start-Process -FilePath $aside -ArgumentList ($replArgs + @('"' + $code + '"')) -RedirectStandardOutput $tmp -NoNewWindow -PassThru
$wd = $null
for ($i = 0; $i -lt 60 -and -not $wd; $i++) { Start-Sleep -Milliseconds 500; $d = Get-ChildItem $sessRoot -Directory | Where-Object { $_.CreationTime -gt $start -and $known -notcontains $_.FullName } | Select-Object -First 1; if ($d) { $wd = $d.FullName } }
if ($wd) {
  foreach ($f in $Files) { if ($f -and (Test-Path $f)) { Copy-Item $f (Join-Path $wd (Split-Path $f -Leaf)) -Force } }
  if ($DataFile -and (Test-Path $DataFile)) { Copy-Item $DataFile (Join-Path $wd '__data.json') -Force }
  Set-Content -Path (Join-Path $wd '__go.txt') -Value 'go' -Encoding UTF8
}
$p.WaitForExit()
Get-Content -Raw -Encoding UTF8 $tmp
Remove-Item $tmp -ErrorAction SilentlyContinue
