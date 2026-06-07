[CmdletBinding()]
param()

& (Join-Path $PSScriptRoot "system.ps1") status
