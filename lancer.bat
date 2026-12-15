@echo off
title StudyPlanner
set PORT=5000
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
  echo Premier lancement : preparation de l'environnement Python...
  py -3 -m venv venv 2>nul || python -m venv venv
)
if not exist "venv\Scripts\python.exe" (
  echo.
  echo Python est introuvable. Installez Python 3.10 ou plus recent depuis https://www.python.org/downloads/
  echo en cochant "Add python.exe to PATH", puis relancez lancer.bat.
  pause
  exit /b 1
)

echo Verification des dependances...
"venv\Scripts\python.exe" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 (
  echo.
  echo Echec de l'installation des dependances : verifiez la connexion Internet, puis relancez lancer.bat.
  pause
  exit /b 1
)

netstat -ano | findstr "LISTENING" | findstr ":%PORT% " >nul
if not errorlevel 1 (
  echo.
  echo Le port %PORT% est deja utilise : StudyPlanner tourne sans doute deja dans une autre fenetre.
  echo Fermez cette autre fenetre, puis relancez lancer.bat.
  pause
  exit /b 1
)

start "" /b powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 3; Start-Process 'http://127.0.0.1:%PORT%'"
echo.
echo   StudyPlanner tourne sur http://127.0.0.1:%PORT%
echo   Pour arreter l'application : fermer cette fenetre.
echo.
"venv\Scripts\python.exe" -m flask --app app run --port %PORT%
pause
