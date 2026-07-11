# Levanta PostgreSQL + MongoDB para ALDIMI-Assist
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "Verificando Docker..."
docker info *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "ERROR: Docker no está corriendo." -ForegroundColor Red
    Write-Host "Abre Docker Desktop y vuelve a ejecutar: .\start_db.ps1"
    exit 1
}

Write-Host "Iniciando contenedores (postgres + mongo)..."
docker compose up -d

if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host ""
Write-Host "Esperando healthchecks..."
Start-Sleep -Seconds 8

Write-Host ""
Write-Host "=== PostgreSQL (aldimi_db) ===" -ForegroundColor Cyan
docker exec aldimi-postgres psql -U postgres -d aldimi_db -c "\dt"

Write-Host ""
Write-Host "=== MongoDB (aldimi_nlp_db) ===" -ForegroundColor Cyan
docker exec aldimi-mongo mongosh --quiet --eval "db.getSiblingDB('aldimi_nlp_db').getCollectionNames()"

Write-Host ""
Write-Host "Listo. URLs del .env:" -ForegroundColor Green
Write-Host "  POSTGRES_URL=postgresql://postgres:***@127.0.0.1:5433/aldimi_db"
Write-Host "  MONGO_URL=mongodb://localhost:27017/"
