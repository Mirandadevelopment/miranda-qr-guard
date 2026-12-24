@echo off
setlocal EnableExtensions
title Miranda QR Guard - Sistema local
cd /d "%~dp0"
set "LOG=%CD%\iniciar-log.txt"
echo Miranda QR Guard - inicio em %DATE% %TIME% > "%LOG%"
echo ============================================================
echo  Miranda QR Guard - analise offline de QR e link
echo  Por Allan Miranda, Mirandadeveloper
echo ============================================================
echo Procura Python 3.10+, instala o 3.12 oficial se faltar,
echo e abre o sistema local. Nenhuma biblioteca externa.
echo.
call :procurar_python
if defined PY_CMD goto :rodar
echo Python nao encontrado. Instalando automaticamente...
echo Precisa de internet. Se o Windows pedir permissao, clique Sim.
where winget >nul 2>&1
if errorlevel 1 goto :fallback_download
winget install -e --id Python.Python.3.12 --source winget --scope user --silent --accept-package-agreements --accept-source-agreements >> "%LOG%" 2>&1
call :atualizar_path
call :procurar_python
if defined PY_CMD goto :rodar
:fallback_download
set "PY_URL=https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe"
set "PY_INSTALLER=%TEMP%\python-3.12.10-amd64.exe"
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri '%PY_URL%' -OutFile '%PY_INSTALLER%' -UseBasicParsing" >> "%LOG%" 2>&1
if errorlevel 1 curl -L --fail -o "%PY_INSTALLER%" "%PY_URL%" >> "%LOG%" 2>&1
if not exist "%PY_INSTALLER%" goto :erro_instalacao
"%PY_INSTALLER%" /passive PrependPath=1 Include_launcher=1 InstallAllUsers=0 >> "%LOG%" 2>&1
call :atualizar_path
call :procurar_python
if defined PY_CMD goto :rodar
goto :erro_instalacao
:rodar
echo Python pronto: %PY_CMD%
%PY_CMD% --version
echo Abrindo Miranda QR Guard em http://127.0.0.1:8771/
echo Cole o conteudo do QR. O link suspeito nunca e aberto.
%PY_CMD% -m miranda_qr_guard serve --port 8771
echo Sistema encerrado.
pause
exit /b 0
:procurar_python
set "PY_CMD="
py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if not errorlevel 1 set "PY_CMD=py -3"
if defined PY_CMD exit /b 0
python -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1
if not errorlevel 1 set "PY_CMD=python"
if defined PY_CMD exit /b 0
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set "PY_CMD="%LOCALAPPDATA%\Programs\Python\Python312\python.exe""
exit /b 0
:atualizar_path
set "PATH=%LOCALAPPDATA%\Programs\Python\Python312;%LOCALAPPDATA%\Programs\Python\Python312\Scripts;%LOCALAPPDATA%\Programs\Python\Launcher;%PATH%"
exit /b 0
:erro_instalacao
echo Nao consegui instalar o Python. Confira internet e tente de novo.
echo Log: %LOG%
echo Manual: https://www.python.org/downloads/windows/ marcando Add python.exe to PATH.
start "" "https://www.python.org/downloads/windows/"
pause
exit /b 1
