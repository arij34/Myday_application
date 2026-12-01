
@echo off
title MyDay - Mon organiseur personnel

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Erreur : environnement virtuel introuvable.
    pause
    exit /b
)

call .venv\Scripts\activate.bat

echo Demarrage de MyDay...
start "" cmd /c "timeout /t 3 /nobreak >nul & start http://127.0.0.1:8000/"

python manage.py runserver 127.0.0.1:8000

pause
