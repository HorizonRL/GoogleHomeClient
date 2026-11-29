<#
.SYNOPSIS
  Uninstalls Home Client for PC for the current user.
  Your settings and automations are kept unless you pass -RemoveData
  (export a backup first from Settings > Backup & restore if you want one).
#>
param([switch]$RemoveData)
$ErrorActionPreference = "Continue"

$AppName = "Home Client for PC"
$Target = Join-Path $env:LOCALAPPDATA "Programs\HomeClient"

Get-Process HomeClient -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Milliseconds 500

Remove-ItemProperty -Path "HKCU:\Software\Microsoft\Windows\CurrentVersion\Run" -Name "GoogleHomeClient" -ErrorAction SilentlyContinue
Remove-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\HomeClient" -Recurse -ErrorAction SilentlyContinue
foreach ($dir in @([Environment]::GetFolderPath("Programs"), [Environment]::GetFolderPath("Desktop"))) {
    Remove-Item (Join-Path $dir "$AppName.lnk") -ErrorAction SilentlyContinue
}
if ($RemoveData) { Remove-Item (Join-Path $env:APPDATA "GoogleHomeClient") -Recurse -Force -ErrorAction SilentlyContinue }

# This script lives inside the folder being deleted, so remove it from a separate process.
Start-Process -WindowStyle Hidden -FilePath "cmd.exe" -ArgumentList "/c timeout /t 2 >nul & rmdir /s /q `"$Target`""
Write-Host "$AppName uninstalled." -ForegroundColor Green
