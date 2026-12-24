$ErrorActionPreference = 'Stop'

$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    throw 'Project virtual environment not found. Create .venv and install requirements.txt first.'
}

& $python -m PyInstaller --clean --noconfirm (Join-Path $PSScriptRoot 'LABBuddy.spec')
& $python -m PyInstaller --clean --noconfirm (Join-Path $PSScriptRoot 'helpdesk.spec')

Write-Host 'Build complete:'
Write-Host (Join-Path $PSScriptRoot 'dist\LABBuddy.exe')
Write-Host (Join-Path $PSScriptRoot 'dist\CareDesk.exe')
