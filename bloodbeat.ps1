# PowerShell entry point. Pass every option to the standard-library CLI verbatim.
$ErrorActionPreference='Stop'
& python "$PSScriptRoot\tools\bloodbeat.py" @args
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
