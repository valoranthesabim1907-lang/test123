@echo off
cd /d %~dp0

net session >nul 2>&1
if %errorLevel% neq 0 (
    powershell -WindowStyle Hidden -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

echo ================================================
echo   IT Manager - Lokal Test Baslatici
echo ================================================
echo.

for /f %%A in ('python oku_ip.py') do set CURR_IP=%%A

echo  Mevcut IP: %CURR_IP%
echo.
set /p NEW_IP=  Yeni IP girin (degismeyecekse Enter basin): 

if "%NEW_IP%"=="" set NEW_IP=%CURR_IP%

echo.
python update_ip.py "%NEW_IP%"
echo.

set SERVER_URL=http://%NEW_IP%:8000
set ADMIN_TOKEN=admin_secret_token_degistir
set AGENT_TOKEN=agent_secret_token_degistir
set CURR_DIR=%~dp0

echo [1/3] Paket kontrolu...
python -c "import fastapi, uvicorn, websockets, psutil, PyQt5, requests, PIL" >nul 2>&1
if %errorLevel% neq 0 (
    echo      Eksik paketler kuruluyor...
    pip install -r requirements.txt --quiet
)

echo.
echo [2/3] Server baslatiliyor...
start "IT-Manager-Server" cmd /k "cd /d %CURR_DIR% && python server.py"
timeout /t 3 /nobreak >nul

echo.
echo [3/3] Agent baslatiliyor...
start "IT-Manager-Agent" cmd /k "cd /d %CURR_DIR% && set SERVER_URL=ws://%NEW_IP%:8000&& set AGENT_TOKEN=agent_secret_token_degistir&& python agent.py"
timeout /t 2 /nobreak >nul

echo.
echo [4/4] Admin Paneli baslatiliyor...
python admin_panel.py

pause