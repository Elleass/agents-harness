param(
  [Parameter(Mandatory=$true)][ValidateSet('prepare','install','verify')][string]$Action,
  [ValidateSet('both','all','codex','claude','opencode')][string]$HostTarget,
  [switch]$Codex,
  [switch]$Claude,
  [switch]$OpenCode,
  [string]$Project,
  [string]$Specialist,
  [string]$DomainProfile,
  [switch]$UpdateSpecialist,
  [switch]$OpenCodeV1,
  [switch]$PreserveOpenCodeFrontmatter,
  [switch]$Replace
)
$ErrorActionPreference='Stop'
$python = Get-Command py -ErrorAction SilentlyContinue
$prefix = @('-3')
if (-not $python) { $python = Get-Command python -ErrorAction Stop; $prefix=@() }
$arguments = @((Join-Path $PSScriptRoot 'setup.py'), $Action)
if ($HostTarget) { $arguments += @('--host', $HostTarget) }
if ($Codex) { $arguments += '--codex' }
if ($Claude) { $arguments += '--claude' }
if ($OpenCode) { $arguments += '--opencode' }
if ($Project) { $arguments += @('--project', $Project) }
if ($Specialist) { $arguments += @('--specialist', $Specialist) }
if ($DomainProfile) { $arguments += @('--domain-profile', $DomainProfile) }
if ($UpdateSpecialist) { $arguments += '--update-specialist' }
if ($OpenCodeV1) { $arguments += '--opencode-v1' }
if ($PreserveOpenCodeFrontmatter) { $arguments += '--preserve-opencode-frontmatter' }
if ($Replace) { $arguments += '--replace' }
& $python.Source @prefix @arguments
exit $LASTEXITCODE
