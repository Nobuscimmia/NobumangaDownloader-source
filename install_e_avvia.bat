@echo off
chcp 65001 >nul
title Nobumangadownloader — Installazione

echo.
echo  ╔══════════════════════════════════════════╗
echo  ║       Nobumangadownloader Setup           ║
echo  ╚══════════════════════════════════════════╝
echo.

:: Controlla Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERRORE] Python non trovato!
    echo  Scarica Python da: https://www.python.org/downloads/
    echo  Assicurati di spuntare "Add Python to PATH" durante l'installazione.
    pause
    exit /b 1
)

echo  [OK] Python trovato
echo.
echo  Installazione dipendenze...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo  [ERRORE] Installazione dipendenze fallita.
    pause
    exit /b 1
)

echo  [OK] Dipendenze installate
echo.
echo  Avvio Nobumangadownloader...
echo.
python nobumangadownloader.py
