# Launch the WebScout Gradio demo on this PC using Groq's hosted Qwen3 (fallback when no AMD GPU is available).
# Prerequisite (once):  setx GROQ_API_KEY "gsk_..."   then open a NEW terminal.
$env:GROQ_API_KEY = [Environment]::GetEnvironmentVariable('GROQ_API_KEY', 'User')
if (-not $env:GROQ_API_KEY) { Write-Error "GROQ_API_KEY is not set. Run: setx GROQ_API_KEY ""gsk_...""" ; exit 1 }
$env:PROVIDER = "groq"
$env:MODEL_NAME = "qwen/qwen3.8-27b"
$env:PYTHONIOENCODING = "utf-8"
Set-Location $PSScriptRoot
if (-not (Test-Path .venv)) { python -m venv .venv; .\.venv\Scripts\python -m pip install -r requirements.txt }
.\.venv\Scripts\python app.py --port 7860
