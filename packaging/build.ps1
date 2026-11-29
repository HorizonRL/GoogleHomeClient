<#
.SYNOPSIS
  Builds Home Client for PC into a standalone app and an installable zip.

.EXAMPLE
  .\packaging\build.ps1               # tests + build
  .\packaging\build.ps1 -SkipTests

.OUTPUTS
  dist\HomeClient\HomeClient.exe                 the app (no Python needed)
  dist\HomeClient-<version>-win64.zip            app + Install.ps1/Uninstall.ps1, to copy to any PC
#>
param([switch]$SkipTests)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$Py = Join-Path $Root ".venv\Scripts\python.exe"
$Build = Join-Path $Root "packaging\build"
$Dist = Join-Path $Root "dist"

function Step($msg) { Write-Host "`n==> $msg" -ForegroundColor Cyan }
function Invoke-Checked { & $args[0] @($args | Select-Object -Skip 1); if ($LASTEXITCODE) { throw "Failed: $($args -join ' ')" } }

Step "Installing dependencies"
if (-not (Test-Path $Py)) { python -m venv .venv }
Invoke-Checked $Py -m pip install -q -r requirements-dev.txt

if (-not $SkipTests) {
    Step "Running tests"
    Invoke-Checked $Py -m pytest -q
}

Step "Preparing icon and version info"
if (Test-Path $Build) { Remove-Item $Build -Recurse -Force }
Invoke-Checked $Py packaging\prepare.py $Build

Step "Building HomeClient.exe (PyInstaller)"
$appDir = Join-Path $Dist "HomeClient"
# A copy running from dist\ locks its files; close it first.
Get-Process HomeClient -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$appDir\*" } | ForEach-Object {
    Write-Host "Closing HomeClient running from dist\ (pid $($_.Id))"
    $_ | Stop-Process -Force; $_ | Wait-Process -Timeout 10 -ErrorAction SilentlyContinue
}
for ($i = 0; (Test-Path $appDir) -and $i -lt 10; $i++) {
    try { Remove-Item $appDir -Recurse -Force -ErrorAction Stop } catch { Start-Sleep -Milliseconds 500 }
}
if (Test-Path $appDir) { throw "Could not clear $appDir (files in use?)" }
Invoke-Checked $Py -m PyInstaller --noconfirm --clean --log-level WARN --distpath $Dist --workpath (Join-Path $Build "pyinstaller") packaging\HomeClient.spec
Copy-Item packaging\Install.ps1, packaging\Uninstall.ps1 $appDir

Step "Creating zip"
$version = (Get-Item (Join-Path $appDir "HomeClient.exe")).VersionInfo.ProductVersion
$zip = Join-Path $Dist "HomeClient-$version-win64.zip"
if (Test-Path $zip) { Remove-Item $zip }
Compress-Archive -Path $appDir -DestinationPath $zip

Step "Done"
Write-Host "App : $appDir\HomeClient.exe"
Write-Host "Zip : $zip"
Write-Host "Install on this PC:  powershell -ExecutionPolicy Bypass -File `"$appDir\Install.ps1`""
