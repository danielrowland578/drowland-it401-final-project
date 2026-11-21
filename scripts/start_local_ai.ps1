$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$runtimePath = Join-Path $projectRoot '.local-ai\runtime\ollama.exe'
if (-not (Test-Path -LiteralPath $runtimePath)) {
    throw 'Run .\.venv\Scripts\python.exe scripts/setup_local_ai.py first.'
}
$env:OLLAMA_HOST = '127.0.0.1:11434'
$env:OLLAMA_MODELS = Join-Path $projectRoot '.local-ai\models'
$env:OLLAMA_NO_CLOUD = '1'
try {
    $null = Invoke-RestMethod 'http://127.0.0.1:11434/api/version' -TimeoutSec 3
    Write-Output 'Ollama is already running on port 11434.'
} catch {
    $runtimeProcess = Start-Process -FilePath $runtimePath -ArgumentList 'serve' -WorkingDirectory $projectRoot -WindowStyle Hidden -RedirectStandardOutput (Join-Path $projectRoot '.local-ai\ollama.stdout.log') -RedirectStandardError (Join-Path $projectRoot '.local-ai\ollama.stderr.log') -PassThru
    Write-Output "Started local Ollama (PID $($runtimeProcess.Id))."
}
