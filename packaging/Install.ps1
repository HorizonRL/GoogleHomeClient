<#
.SYNOPSIS
  Installs (or upgrades) Home Client for PC for the current user. No admin rights needed.

  - Copies the app to %LOCALAPPDATA%\Programs\HomeClient
  - Adds Start menu and desktop shortcuts
  - Registers it in Settings > Apps (with an uninstaller)
  - Keeps your settings and automations (stored in %APPDATA%\GoogleHomeClient)

  Run it from the extracted app folder:
    powershell -ExecutionPolicy Bypass -File .\Install.ps1 [-NoDesktopShortcut] [-NoLaunch]
#>
param([switch]$NoDesktopShortcut, [switch]$NoLaunch)
$ErrorActionPreference = "Stop"

$AppName = "Home Client for PC"
$Source = $PSScriptRoot
$Target = Join-Path $env:LOCALAPPDATA "Programs\HomeClient"
$Exe = Join-Path $Target "HomeClient.exe"
$UninstallKey = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\HomeClient"

if (-not (Test-Path (Join-Path $Source "HomeClient.exe"))) {
    throw "HomeClient.exe not found next to Install.ps1. Run this script from the extracted app folder."
}
if ((Resolve-Path $Source).Path -eq $Target) { throw "Already running from the install folder." }

# Stop a running copy so its files can be replaced (it is restarted at the end).
$running = Get-Process HomeClient -ErrorAction SilentlyContinue
if ($running) {
    Write-Host "Closing the running app..."
    $running | Stop-Process -Force
    $running | Wait-Process -Timeout 10 -ErrorAction SilentlyContinue
}

Write-Host "Installing to $Target"
if (Test-Path $Target) { Remove-Item $Target -Recurse -Force }
New-Item -ItemType Directory -Force $Target | Out-Null
Copy-Item (Join-Path $Source "*") $Target -Recurse -Force

# Shortcuts
$shell = New-Object -ComObject WScript.Shell
$links = @(Join-Path ([Environment]::GetFolderPath("Programs")) "$AppName.lnk")
if (-not $NoDesktopShortcut) { $links += Join-Path ([Environment]::GetFolderPath("Desktop")) "$AppName.lnk" }
foreach ($path in $links) {
    $lnk = $shell.CreateShortcut($path)
    $lnk.TargetPath = $Exe
    $lnk.WorkingDirectory = $Target
    $lnk.IconLocation = "$Exe,0"
    $lnk.Description = $AppName
    $lnk.Save()
}

# Settings > Apps entry
$version = (Get-Item $Exe).VersionInfo.ProductVersion
$size = [int]((Get-ChildItem $Target -Recurse | Measure-Object Length -Sum).Sum / 1KB)
New-Item -Path $UninstallKey -Force | Out-Null
$props = @{
    DisplayName     = $AppName
    DisplayVersion  = $version
    DisplayIcon     = "$Exe,0"
    Publisher       = "Home Client"
    InstallLocation = $Target
    UninstallString = "powershell.exe -NoProfile -ExecutionPolicy Bypass -File `"$Target\Uninstall.ps1`""
    NoModify        = 1
    NoRepair        = 1
    EstimatedSize   = $size
}
foreach ($k in $props.Keys) {
    $type = if ($props[$k] -is [int]) { "DWord" } else { "String" }
    New-ItemProperty -Path $UninstallKey -Name $k -Value $props[$k] -PropertyType $type -Force | Out-Null
}

# If "Start with Windows" was on, point it at the installed copy.
$run = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run"
if (Get-ItemProperty -Path $run -Name "GoogleHomeClient" -ErrorAction SilentlyContinue) {
    Set-ItemProperty -Path $run -Name "GoogleHomeClient" -Value "`"$Exe`" --autostart"
}

Write-Host "$AppName $version installed." -ForegroundColor Green
if (-not $NoLaunch) { Start-Process $Exe }
