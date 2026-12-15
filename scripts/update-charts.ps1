# Redraw the profile charts and push them when they changed.
# Manual fallback. The daily run is now the GitHub Actions workflow .github/workflows/charts.yml.
# Uses the token of the GitHub CLI (gh auth login). Counts private repos too (INCLUDE_PRIVATE);
# only totals reach the SVGs, never repo names or commit messages.

$ErrorActionPreference = 'Continue'
$repo = Split-Path -Parent $PSScriptRoot
Set-Location $repo
$log = Join-Path $PSScriptRoot 'update-charts.log'

function Write-Log([string]$message) {
    "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $message" | Out-File -FilePath $log -Append -Encoding utf8
}

git pull --ff-only --quiet
if ($LASTEXITCODE -ne 0) { Write-Log 'ERROR git pull failed'; exit 1 }

$env:GH_TOKEN = (gh auth token | Out-String).Trim()
if (-not $env:GH_TOKEN) { Write-Log 'ERROR no token from gh auth token'; exit 1 }

# Python on Windows may not trust GitHub's certificate chain; Git's bundle does.
$ca = 'C:\Program Files\Git\mingw64\etc\ssl\certs\ca-bundle.crt'
if (Test-Path $ca) { $env:SSL_CERT_FILE = $ca }

$env:INCLUDE_PRIVATE = '1'

$output = python -I scripts/render_charts.py | Out-String
if ($LASTEXITCODE -ne 0) { Write-Log "ERROR render_charts.py failed: $output"; exit 1 }
Write-Log $output.Trim()

git add assets/charts
git diff --cached --quiet
if ($LASTEXITCODE -eq 0) { Write-Log 'no change'; exit 0 }

git commit --quiet -m 'Update profile charts'
git push --quiet
if ($LASTEXITCODE -ne 0) { Write-Log 'ERROR git push failed'; exit 1 }
Write-Log 'pushed'

# Keep the log short.
$lines = Get-Content $log
if ($lines.Count -gt 300) { $lines | Select-Object -Last 300 | Set-Content $log -Encoding utf8 }
