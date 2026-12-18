@echo off
REM NSTECH | OPENTECH - Gestao de Notas Escrituradas (Windows)
cd /d "%~dp0"

REM Localiza o Python real (o atalho da Microsoft Store em WindowsApps nao executa nada)
set "PY="
for /f "delims=" %%I in ('where python 2^>nul ^| findstr /v /i "WindowsApps"') do if not defined PY set "PY=%%I"
if not defined PY (
  for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do if exist "%%D\python.exe" set "PY=%%D\python.exe"
)
if not defined PY (
  for /d %%D in ("%ProgramFiles%\Python3*") do if exist "%%D\python.exe" set "PY=%%D\python.exe"
)
if not defined PY (
  echo Python nao encontrado. Instale em https://www.python.org/downloads/ ^(marque "Add python.exe to PATH"^).
  pause
  exit /b 1
)

if not exist .venv\Scripts\activate.bat (
  echo Criando ambiente virtual...
  "%PY%" -m venv .venv
  if errorlevel 1 ( echo Falha ao criar o ambiente virtual. & pause & exit /b 1 )
)
call .venv\Scripts\activate
python -c "import flask, pandas, openpyxl, xlrd" 2>nul
if errorlevel 1 (
  echo Instalando dependencias...
  pip install -r requirements.txt
  if errorlevel 1 ( echo Falha ao instalar dependencias. & pause & exit /b 1 )
)
python run.py %*
