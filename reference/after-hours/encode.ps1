# Binary handles, so the same path works in Windows PowerShell 5.1 and PowerShell 7.
param([switch]$Portrait)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
function New-FilmProcess([string]$file,[string]$arguments,[bool]$writer) {
    $p=New-Object Diagnostics.Process
    $p.StartInfo.FileName = $file
    $p.StartInfo.Arguments = $arguments
    $p.StartInfo.WorkingDirectory=$PSScriptRoot
    $p.StartInfo.UseShellExecute=$false
    $p.StartInfo.CreateNoWindow=$true
    $p.StartInfo.RedirectStandardOutput=$writer
    $p.StartInfo.RedirectStandardInput= -not $writer
    [void]$p.Start()
    return $p
}
$ff=(Get-Command ffmpeg.exe).Source
$flags='-loglevel error -y -f rawvideo -pix_fmt rgba -s:v 1920x1080 -r 60 -i pipe:0 -an -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset medium -threads 12 -crf 17.5 -maxrate 23M -bufsize 36M -g 120 -profile:v high -level 4.2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart picture.mp4'
if($Portrait){ $flags=$flags.Replace('1920x1080','1080x1920') }
$encoder=New-FilmProcess $ff $flags $false
$render=New-FilmProcess "$PSScriptRoot\stage.exe" '' $true
try { $render.StandardOutput.BaseStream.CopyTo($encoder.StandardInput.BaseStream,1048576) }
finally { $encoder.StandardInput.Close(); $render.StandardOutput.Close() }
$render.WaitForExit(); $encoder.WaitForExit()
if($render.ExitCode -or $encoder.ExitCode){ throw 'Render failed' }
$frames = ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 picture.mp4
if($frames -ne '4800'){throw "Expected 4800 frames, received $frames"}
Write-Output "All $frames frames rendered."
