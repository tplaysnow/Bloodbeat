$env:BLOOD_CACHE_DIR = "$PSScriptRoot\.cache"
$env:BLOOD_JOBS=6
if(-not $env:BLOOD_CC){$env:BLOOD_CC="$env:ProgramFiles\LLVM\bin\clang.exe"}
if(-not $env:BLOOD_HOME){$env:BLOOD_HOME = "$HOME\Downloads\blood-0.0.23-windows-x86_64"}
$env:PATH = "$env:BLOOD_HOME\bin;$(Split-Path $env:BLOOD_CC);$env:PATH"
$env:LINK = 'libvcruntime.lib'
# clang may pick a Visual Studio without the C++ tools by itself, so point it at one that has them.
$programs = ${env:ProgramFiles(x86)}
$vs = & "$programs\Microsoft Visual Studio\Installer\vswhere.exe" -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
$msvc = $vs | ForEach-Object { Get-ChildItem "$_\VC\Tools\MSVC" -Directory -ErrorAction SilentlyContinue } |
  Where-Object { Test-Path "$($_.FullName)\lib\x64\msvcrt.lib" } | Sort-Object { [version]$_.Name } | Select-Object -Last 1
$kits = (Get-ItemProperty 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows Kits\Installed Roots' -ErrorAction SilentlyContinue).KitsRoot10
$kits = if ($kits) { $kits.TrimEnd('\') } else { "$programs\Windows Kits\10" }
$sdk = Get-ChildItem "$kits\Lib" -Directory -ErrorAction SilentlyContinue |
  Where-Object { Test-Path "$($_.FullName)\um\x64\user32.lib" } | Sort-Object { [version]$_.Name } | Select-Object -Last 1
if (-not $msvc -or -not $sdk) { throw 'Visual Studio C++ tools (x64) or the Windows SDK were not found.' }
$env:VCToolsInstallDir = "$($msvc.FullName)\"
$env:WindowsSdkDir = "$kits\"
$env:UniversalCRTSdkDir = "$kits\"
$env:WindowsSDKVersion = "$($sdk.Name)\"
$env:INCLUDE = "$($msvc.FullName)\include;" + (('ucrt', 'shared', 'um', 'winrt' | ForEach-Object { "$kits\Include\$($sdk.Name)\$_" }) -join ';')
$env:LIB = "$($msvc.FullName)\lib\x64;$($sdk.FullName)\ucrt\x64;$($sdk.FullName)\um\x64"
