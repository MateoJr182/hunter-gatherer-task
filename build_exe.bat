@echo off
REM Genera el ejecutable para Windows (dist\CazaRecoleccion.exe).
REM Requisitos: Python 3 instalado (con tkinter, viene por defecto en el instalador de python.org).
REM Uso: doble clic en este archivo, o ejecutarlo desde la carpeta del proyecto.
cd /d "%~dp0"
python -m pip install --upgrade pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name CazaRecoleccion main.py
echo.
echo Listo: el ejecutable quedo en la carpeta dist\CazaRecoleccion.exe
pause
