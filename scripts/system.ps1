[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)]
  [ValidateSet("start", "stop", "status", "restart")]
  [string]$Action
)

$ErrorActionPreference = "Stop"

$script:RepoRoot = Split-Path -Parent $PSScriptRoot
$script:RuntimeDir = Join-Path $script:RepoRoot "runtime"
$script:LogDir = Join-Path $script:RuntimeDir "logs"
$script:ApiDir = Join-Path $script:RepoRoot "apps/api"
$script:WebDir = Join-Path $script:RepoRoot "apps/web"
$script:ApiPidFile = Join-Path $script:RuntimeDir "api.pid"
$script:WebPidFile = Join-Path $script:RuntimeDir "web.pid"

function Ensure-RuntimePaths {
  if (-not (Test-Path $script:RuntimeDir)) {
    New-Item -ItemType Directory -Path $script:RuntimeDir | Out-Null
  }

  if (-not (Test-Path $script:LogDir)) {
    New-Item -ItemType Directory -Path $script:LogDir | Out-Null
  }
}

function Get-ManagedPython {
  $venvPython = Join-Path $script:ApiDir ".venv/Scripts/python.exe"
  if (Test-Path $venvPython) {
    return $venvPython
  }

  return "python"
}

function Get-PidFromFile([string]$PidFile) {
  if (-not (Test-Path $PidFile)) {
    return $null
  }

  $rawValue = (Get-Content $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1)
  if (-not $rawValue) {
    return $null
  }

  try {
    return [int]$rawValue
  } catch {
    return $null
  }
}

function Get-ManagedProcess([string]$PidFile) {
  $managedPid = Get-PidFromFile -PidFile $PidFile
  if (-not $managedPid) {
    return $null
  }

  try {
    return Get-Process -Id $managedPid -ErrorAction Stop
  } catch {
    Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
    return $null
  }
}

function Start-ManagedProcess {
  param(
    [Parameter(Mandatory = $true)]
    [string]$Name,
    [Parameter(Mandatory = $true)]
    [string]$PidFile,
    [Parameter(Mandatory = $true)]
    [string]$Command
  )

  $existing = Get-ManagedProcess -PidFile $PidFile
  if ($existing) {
    Write-Host "$Name already running (PID $($existing.Id))."
    return
  }

  $stdoutLog = Join-Path $script:LogDir "$Name.out.log"
  $stderrLog = Join-Path $script:LogDir "$Name.err.log"

  $process = Start-Process `
    -FilePath "powershell.exe" `
    -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", $Command) `
    -WorkingDirectory $script:RepoRoot `
    -WindowStyle Hidden `
    -RedirectStandardOutput $stdoutLog `
    -RedirectStandardError $stderrLog `
    -PassThru

  Set-Content -Path $PidFile -Value $process.Id
  Write-Host "$Name started (PID $($process.Id))."
}

function Stop-ManagedProcess {
  param(
    [Parameter(Mandatory = $true)]
    [string]$Name,
    [Parameter(Mandatory = $true)]
    [string]$PidFile
  )

  $process = Get-ManagedProcess -PidFile $PidFile
  if (-not $process) {
    Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
    Write-Host "$Name is not running."
    return
  }

  Stop-Process -Id $process.Id -Force
  Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
  Write-Host "$Name stopped."
}

function Start-Postgres {
  Push-Location $script:RepoRoot
  try {
    & docker-compose up -d postgres
    if ($LASTEXITCODE -ne 0) {
      throw "Failed to start postgres via docker-compose."
    }
  } finally {
    Pop-Location
  }
}

function Stop-Postgres {
  Push-Location $script:RepoRoot
  try {
    & docker-compose stop postgres
    if ($LASTEXITCODE -ne 0) {
      Write-Host "postgres: unable to stop via docker-compose (Docker may be unavailable)."
    }
  } finally {
    Pop-Location
  }
}

function Show-PostgresStatus {
  Push-Location $script:RepoRoot
  try {
    try {
      $statusOutput = & docker-compose ps postgres 2>&1
    } catch {
      Write-Host "postgres: unavailable (Docker is not running or access is denied)"
      return
    }

    if ($LASTEXITCODE -ne 0) {
      Write-Host "postgres: unavailable (Docker is not running or access is denied)"
      return
    }

    $statusOutput | Out-Host
  } finally {
    Pop-Location
  }
}

function Start-Api {
  $pythonExe = Get-ManagedPython
  $command = @"
Set-Location '$script:ApiDir'
& '$pythonExe' -m alembic upgrade head
if (`$LASTEXITCODE -ne 0) { exit `$LASTEXITCODE }
& '$pythonExe' -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
"@

  Start-ManagedProcess -Name "api" -PidFile $script:ApiPidFile -Command $command
}

function Start-Web {
  $command = @"
Set-Location '$script:WebDir'
& 'npm.cmd' run dev -- --host 127.0.0.1 --port 5173
"@

  Start-ManagedProcess -Name "web" -PidFile $script:WebPidFile -Command $command
}

function Show-ManagedStatus {
  param(
    [Parameter(Mandatory = $true)]
    [string]$Name,
    [Parameter(Mandatory = $true)]
    [string]$PidFile
  )

  $process = Get-ManagedProcess -PidFile $PidFile
  if ($process) {
    Write-Host "${Name}: running (PID $($process.Id))"
  } else {
    Write-Host "${Name}: stopped"
  }
}

Ensure-RuntimePaths

switch ($Action) {
  "start" {
    Start-Postgres
    Start-Api
    Start-Web
    Write-Host ""
    Write-Host "LexiFox local stack is starting."
    Write-Host "API: http://127.0.0.1:8000"
    Write-Host "Web: http://127.0.0.1:5173"
  }
  "stop" {
    Stop-ManagedProcess -Name "web" -PidFile $script:WebPidFile
    Stop-ManagedProcess -Name "api" -PidFile $script:ApiPidFile
    Stop-Postgres
  }
  "status" {
    Show-ManagedStatus -Name "api" -PidFile $script:ApiPidFile
    Show-ManagedStatus -Name "web" -PidFile $script:WebPidFile
    Show-PostgresStatus
  }
  "restart" {
    & $PSCommandPath stop
    Start-Sleep -Seconds 2
    & $PSCommandPath start
  }
}
