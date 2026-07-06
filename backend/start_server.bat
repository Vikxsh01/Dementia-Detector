@echo off
:: ============================================================
::  start_server.bat  —  Run the Flask backend
::  Usage: Double-click this file OR run it in a terminal
::  Keep this window open while using the app
:: ============================================================

title Dementia AI - Flask Server

echo.
echo  =========================================
echo   Dementia Detector - Flask Backend
echo  =========================================
echo   Health : http://localhost:5000/
echo   Predict: POST http://localhost:5000/predict
echo  =========================================
echo   Press CTRL+C to stop the server
echo  =========================================
echo.

cd /d "%~dp0"
python app.py

:: If Python exits (crash or CTRL+C), pause so you can read the error
echo.
echo  Server stopped. Press any key to close.
pause > nul
