# HP YouTube data: weekly auto-update + deploy
# Runs from Windows Task Scheduler every week.
# To test manually: right-click this file -> "Run with PowerShell"
# (Script kept ASCII-only so Windows PowerShell 5.1 parses it correctly.)

$ErrorActionPreference = "Continue"
$hp  = "C:\Users\Owner\Downloads\Mybrain\HP"
$log = Join-Path $hp "weekly_update.log"

# Force UTF-8 so Python's Japanese output does not crash
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}

# Put python / node / firebase on PATH
$py = "C:\Users\Owner\AppData\Local\Programs\Python\Python313\python.exe"
if (-not (Test-Path $py)) { $py = "python" }
$node = "C:\Program Files\nodejs"
$npm  = Join-Path $env:APPDATA "npm"
$env:PATH = "$node;$npm;$env:PATH"
$firebase = Join-Path $npm "firebase.cmd"

Set-Location $hp

function Log($msg) { Add-Content -Path $log -Value $msg -Encoding UTF8 }

Log "===== $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')  START ====="

# 1) Fetch latest YouTube data and rewrite index.html
$out1 = & $py "$hp\update_youtube.py" 2>&1 | Out-String
Log $out1
if ($LASTEXITCODE -ne 0) { Log "!! update_youtube.py failed (code $LASTEXITCODE). Skipping deploy." ; Log "" ; exit 1 }

# 2) Publish to Firebase Hosting
$out2 = & $firebase deploy --only hosting --non-interactive 2>&1 | Out-String
Log $out2
if ($out2 -match "Deploy complete") { Log ">> DEPLOY OK" } else { Log "!! DEPLOY may have failed" }

Log "===== $(Get-Date -Format 'HH:mm:ss')  DONE =====`r`n"
