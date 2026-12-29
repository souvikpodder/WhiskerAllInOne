param(
    [string]$ProjectDir = "D:\Whiskerwood-Project",
    [string]$UECmd = "D:\UE5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe",
    [switch]$SkipCook
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$LoomExe = Join-Path $ProjectDir "Plugins\Loom\Binaries\ThirdParty\Loom\Win64\loom.exe"
$ModJunction = Join-Path $ProjectDir "Content\Mods\WhiskerAllInOne"
$InstalledDir = Join-Path $env:LOCALAPPDATA "Whiskerwood\Saved\mods\WhiskerAllInOne"
$StageDir = Join-Path $RepoRoot "dist\workshop"

if (-not (Test-Path $ModJunction)) {
    throw "Expected mod folder/junction at $ModJunction"
}

Write-Host "Running loom check..."
& $LoomExe check --project $ProjectDir --json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if (-not $SkipCook) {
    Write-Host "Running LoomBuild..."
    & $UECmd (Join-Path $ProjectDir "Whiskerwood.uproject") -run=LoomBuild -unattended -nop4 -nosplash
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    Write-Host "Running WWModCook..."
    & $UECmd (Join-Path $ProjectDir "Whiskerwood.uproject") -run=WWModCook -Mod=WhiskerAllInOne -unattended -nop4 -nosplash
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}

New-Item -ItemType Directory -Force -Path $StageDir | Out-Null
Copy-Item (Join-Path $InstalledDir "WhiskerAllInOne.pak") (Join-Path $StageDir "WhiskerAllInOne.pak") -Force
Copy-Item (Join-Path $RepoRoot "mod\WhiskerAllInOne.uplugin") (Join-Path $StageDir "WhiskerAllInOne.uplugin") -Force
Copy-Item (Join-Path $RepoRoot "mod\WhiskerAllInOne.uplugin") (Join-Path $InstalledDir "WhiskerAllInOne.uplugin") -Force
Copy-Item (Join-Path $RepoRoot "mod\README.txt") (Join-Path $StageDir "README.txt") -Force

Write-Host "Staged Steam Workshop payload at: $StageDir"
Get-ChildItem $StageDir | Format-Table Name, Length, LastWriteTime
