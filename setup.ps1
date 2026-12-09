param(
  [Parameter(Mandatory=$true)][ValidateSet('prepare','install','verify')][string]$Action,
  [ValidateSet('both','codex','claude')][string]$HostTarget='both',
  [switch]$Replace
)
$ErrorActionPreference='Stop'
$python = Get-Command py -ErrorAction SilentlyContinue
$prefix = @('-3')
if (-not $python) { $python = Get-Command python -ErrorAction Stop; $prefix=@() }
$arguments = @((Join-Path $PSScriptRoot 'setup.py'), $Action, '--host', $HostTarget)
if ($Replace) { $arguments += '--replace' }
& $python.Source @prefix @arguments
exit $LASTEXITCODE
