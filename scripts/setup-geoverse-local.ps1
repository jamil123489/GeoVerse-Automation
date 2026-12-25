param(
  [switch]$SkipInstall,
  [switch]$NoStudio
)

$ErrorActionPreference = "Stop"
$root = Resolve-Path (Join-Path $PSScriptRoot "..")
Set-Location $root

Write-Host "GeoVerse local-first setup" -ForegroundColor Cyan
Write-Host "Repository: $root"

$node = Get-Command node -ErrorAction SilentlyContinue
$pnpm = Get-Command pnpm -ErrorAction SilentlyContinue
if (-not $node) { throw "Node.js 24+ is required. Install Node.js, then rerun this script." }
if (-not $pnpm) { throw "pnpm 11 is required. Enable Corepack or install pnpm, then rerun." }

$nodeVersion = (& node -p "process.versions.node").Trim()
$major = [int]($nodeVersion.Split('.')[0])
if ($major -lt 24) { throw "Node.js 24+ required; found $nodeVersion." }

$pnpmVersion = (& pnpm --version).Trim()
if ([int]($pnpmVersion.Split('.')[0]) -lt 11) { throw "pnpm 11+ required; found $pnpmVersion." }

if (-not (Test-Path ".env")) {
  Copy-Item ".env.geoverse-local.example" ".env"
  Write-Host "Created .env from the local-first profile." -ForegroundColor Green
} else {
  Write-Host "Existing .env preserved; no credentials or settings were overwritten." -ForegroundColor Yellow
}

if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
  Write-Warning "FFmpeg was not found on PATH. Install FFmpeg for local video rendering."
}
if (-not (Get-Command ffprobe -ErrorAction SilentlyContinue)) {
  Write-Warning "ffprobe was not found on PATH. Install FFmpeg with ffprobe for output validation."
}

if (-not $SkipInstall) {
  Write-Host "Installing dependencies..." -ForegroundColor Cyan
  pnpm install
}

Write-Host "Running local diagnostics (no media generation)..." -ForegroundColor Cyan
pnpm ys doctor

Write-Host ""
Write-Host "Setup checks finished." -ForegroundColor Green
Write-Host "The Studio dashboard does not itself generate AI media. Agent-driven generation may use an existing Claude Code login or configured providers."
Write-Host "Review active providers and costs before creating/running an episode."
if (-not $NoStudio) {
  Write-Host "Starting GeoVerse Studio at http://localhost:3100 ..." -ForegroundColor Cyan
  pnpm studio
}
