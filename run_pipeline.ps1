# From The Wasteland — full autogen pipeline
# Usage:
#   .\run_pipeline.ps1                    # generate all scripts
#   .\run_pipeline.ps1 -Episodes ep02 ep03
#   .\run_pipeline.ps1 -Audio -Episodes ep02
#   .\run_pipeline.ps1 -All -Audio

param(
    [string[]]$Episodes = @(),
    [switch]$All,
    [switch]$Audio,
    [switch]$Force
)

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$scriptArgs = @()
if ($All) { $scriptArgs += "--all" }
elseif ($Episodes.Count -gt 0) { $scriptArgs += "--episodes"; $scriptArgs += $Episodes }
else { $scriptArgs += "--all" }
if ($Force) { $scriptArgs += "--force" }

Write-Host "=== Autogenerating scripts ===" -ForegroundColor Cyan
python autogenerate_scripts.py @scriptArgs

if ($Audio) {
    Write-Host "=== Generating audio ===" -ForegroundColor Cyan
    if ($All -or $Episodes.Count -eq 0) {
        python generate_podcast.py --all
    } else {
        foreach ($ep in $Episodes) {
            python generate_podcast.py --episode $ep
        }
    }
}

Write-Host "=== Done ===" -ForegroundColor Green
Write-Host "Scripts:  $Root\scripts\"
Write-Host "Manifests: $Root\manifests\"
Write-Host "NotebookLM: $Root\notebooklm-sources\"