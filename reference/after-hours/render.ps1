# Bloodbox | After Hours. Render the offline Windows demo in either format or both.
param([ValidateSet('Both','Wide','Vertical')][string]$Layout='Both')
$ErrorActionPreference='Stop'
Push-Location $PSScriptRoot
$formatFile="$PSScriptRoot\film\format.blood"
$previous=[IO.File]::ReadAllText($formatFile)
try {
    . "$PSScriptRoot\setup.ps1"
    foreach ($tool in 'blood.exe','ffmpeg.exe','ffprobe.exe') { $null=Get-Command $tool }
    if (-not (Test-Path -LiteralPath $env:BLOOD_CC)) { throw 'Set BLOOD_CC to clang.exe.' }
    if(-not (Test-Path '.cache')){ New-Item -ItemType Directory .cache | Out-Null }
    # Give Blood a local package root. Its compiler cache must live outside this directory.
    if(-not (Test-Path 'film\.git')){ New-Item -ItemType Directory film\.git | Out-Null }
    & "$PSScriptRoot\type.ps1"
    & "$PSScriptRoot\prepare.ps1"
    $audioReady=$false
    foreach($orientation in 'Wide','Vertical') {
        if($Layout -ne 'Both' -and $Layout -ne $orientation){continue}
        $isTall=$orientation -eq 'Vertical'
        if($isTall) { $w='1080.0'; $h='1920.0'; $tall='true' }
        else { $w='1920.0'; $h='1080.0'; $tall='false' }
        $spec=@"
namespace film
pub const TALL: bool = $tall
pub const W: f32 = $w
pub const H: f32 = $h
"@
        [IO.File]::WriteAllText($formatFile, $spec+[Environment]::NewLine)
        Write-Output "Building Bloodbox $orientation"
        Set-Location "$PSScriptRoot\film"
        blood check
        if($LASTEXITCODE){throw 'Blood check failed'}
        blood lint
        if($LASTEXITCODE){throw 'Blood lint failed'}
        blood build film.main --release -o ..\stage.exe
        if($LASTEXITCODE){throw 'Blood build failed'}
        Set-Location $PSScriptRoot
        if(-not $audioReady) {
            .\stage.exe --score
            if($LASTEXITCODE -or (Get-Item music.f32).Length -ne 30720000){ throw 'Score failed' }
            .\stage.exe --sound
            if($LASTEXITCODE -or (Get-Item effects.f32).Length -ne 30720000){ throw 'Foley failed' }
            & "$PSScriptRoot\mix.ps1"
            $audioReady=$true
        }
        & "$PSScriptRoot\encode.ps1" -Portrait:$isTall
        $out="Bloodbox-After-Hours-$orientation.mp4"
        ffmpeg -loglevel error -y -i picture.mp4 -i master.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -ar 48000 -movflags +faststart -metadata 'title=Bloodbox | After Hours' $out
        if($LASTEXITCODE){throw 'MP4 export failed'}
        Write-Output "Ready $PSScriptRoot\$([string]$out)"
    }
} finally {
    [IO.File]::WriteAllText($formatFile,$previous)
    Pop-Location
}
