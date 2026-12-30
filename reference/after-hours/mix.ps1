# The score and the mechanical sounds are separate, sample-synchronous stereo buses.
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$mix='[0:a]highpass=f=26,equalizer=f=265:width_type=o:w=1.3:g=-1.25,equalizer=f=7200:width_type=o:w=1.75:g=1.5,volume=0.72[score];[1:a]highpass=f=43,volume=0.65[foley];[score][foley]amix=inputs=2:duration=first:normalize=0,acompressor=threshold=0.37:ratio=1.7:attack=14:release=120:makeup=1.07,alimiter=limit=0.808:attack=4:release=100:level=false:latency=true[out]'
ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i music.f32 -f f32le -ar 48000 -ac 2 -i effects.f32 -filter_complex $mix -map '[out]' -c:a pcm_s24le master.wav
if($LASTEXITCODE){throw 'Music mix failed'}
