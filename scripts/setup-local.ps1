$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
function Invoke-Python {
    & .\.venv\Scripts\python.exe @args
    if ($LASTEXITCODE -ne 0) { throw "Python terminó con código $LASTEXITCODE" }
}
if (!(Test-Path '.venv\Scripts\python.exe')) {
    py -3.12 -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Instale Python 3.12 o cree el entorno virtual manualmente.' }
}
Invoke-Python -m pip install -r requirements-local.txt
if (!(Test-Path '.env')) {
    $secret = & .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(64))"
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo generar SECRET_KEY.' }
    (Get-Content '.env.local.example' -Raw).Replace("SECRET_KEY=", "SECRET_KEY=$secret") | Set-Content '.env' -Encoding ascii
}
Write-Host 'Configure DB_PASSWORD en .env y cree crm_inteligente en PostgreSQL antes de continuar.'
if (!(Select-String -Path '.env' -Pattern '^DB_PASSWORD=.+
Invoke-Python manage.py migrate
Invoke-Python manage.py makemigrations --check --dry-run
Invoke-Python manage.py test
Write-Host 'Para crear administrador: .\.venv\Scripts\python.exe manage.py createsuperuser'
Write-Host 'Para iniciar: .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000'
 -Quiet)) { throw 'Configure DB_PASSWORD y ejecute nuevamente este script.' }
Invoke-Python manage.py check
Invoke-Python manage.py migrate
Invoke-Python manage.py makemigrations --check --dry-run
Invoke-Python manage.py test
Write-Host 'Para crear administrador: .\.venv\Scripts\python.exe manage.py createsuperuser'
Write-Host 'Para iniciar: .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000'
