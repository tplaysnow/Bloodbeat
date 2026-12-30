param([switch]$Graphics,[switch]$Doctor)
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
try {
    . "$PSScriptRoot\setup.ps1"
    if (-not (Test-Path -LiteralPath $env:BLOOD_CC)) { throw 'Set BLOOD_CC to clang.exe.' }
    if ($Doctor) {
        blood --version
        if ($LASTEXITCODE) { throw 'Cannot start Blood' }
        return
    }
    foreach ($d in 'film\.git','.cache','cache','assets') {New-Item -ItemType Directory -Force $d | Out-Null}
    if ($Graphics) { & "$PSScriptRoot\type.ps1" }
    Set-Location "$PSScriptRoot\film"
    blood check
    if ($LASTEXITCODE) { throw 'Blood check failed' }
    blood lint
    if ($LASTEXITCODE) { throw 'Blood lint failed' }
    blood build film.main --release -o ..\stage.exe
    if ($LASTEXITCODE) { throw 'Blood build failed' }
} finally { Pop-Location }
