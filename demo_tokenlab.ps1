# Launch the WebScout Gradio demo on this PC using AMD Token Lab
# (OpenAI-compatible API for open models served on AMD GPUs: https://notebooks.amd.com/tokenlab).
# Prerequisite (once):  setx TOKENLAB_API_KEY "..."   then open a NEW terminal.
$env:TOKENLAB_API_KEY = [Environment]::GetEnvironmentVariable('TOKENLAB_API_KEY', 'User')
if (-not $env:TOKENLAB_API_KEY) { Write-Error "TOKENLAB_API_KEY is not set. Run: setx TOKENLAB_API_KEY ""...""" ; exit 1 }
$env:PROVIDER = "tokenlab"
$env:MODEL_NAME = "Qwen3.8-27B"
$env:PYTHONIOENCODING = "utf-8"
Set-Location $PSScriptRoot
if (-not (Test-Path .venv)) { python -m venv .venv; .\.venv\Scripts\python -m pip install -r requirements.txt }
.\.venv\Scripts\python app.py --port 7860
