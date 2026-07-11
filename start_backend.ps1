# -*- coding: utf-8 -*-
# ALDIMI-Assist backend — arrancar en puerto 8080 (OCR usa 8000)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPython)) {
    Write-Host "Creando entorno virtual..."
    py -3.12 -m venv .venv
    & $venvPython -m pip install -q --upgrade pip
    & $venvPython -m pip install -q -r requirements.txt
}

Write-Host "Backend ALDIMI-Assist -> http://localhost:8080"
Write-Host "Swagger -> http://localhost:8080/docs"
Write-Host ""
& $venvPython -m uvicorn main:app --host 127.0.0.1 --port 8080 --reload
