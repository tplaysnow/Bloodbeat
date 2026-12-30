$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force cache | Out-Null
foreach ($item in Get-ChildItem assets -Filter *.png){
    $file = "cache/"+$item.BaseName+".raw"
    if(!(Test-Path $file) -or $item.LastWriteTime -gt (Get-Item $file).LastWriteTime){
        ffmpeg -v error -y -i $item.FullName -pix_fmt rgba -f rawvideo $file
        if ($LASTEXITCODE -ne 0) {throw "Image decode failed $file"}
    }
}
