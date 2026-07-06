@echo off
:: ============================================================
::  test_api.bat  —  Test Flask API endpoints with curl
::  Usage: Open a NEW terminal (Flask must already be running)
::         then run:  test_api.bat
:: ============================================================

title Dementia AI - API Tests

echo.
echo  =========================================
echo   Dementia Detector - API Test Suite
echo  =========================================
echo.

:: ── Test 1: Health check ─────────────────────────────────────
echo [TEST 1] GET / - Health Check
echo  Sending request...
echo.
curl -s -X GET http://localhost:5000/
echo.
echo  ─────────────────────────────────────────
echo.

:: ── Test 2: POST /predict with no file ───────────────────────
echo [TEST 2] POST /predict - No file (expect 400 error)
echo  Sending request...
echo.
curl -s -X POST http://localhost:5000/predict
echo.
echo  ─────────────────────────────────────────
echo.

:: ── Test 3: POST /predict with a real image file ─────────────
echo [TEST 3] POST /predict - With image file (expect prediction)
echo  Sending request...
echo.

:: Uses favicon.ico from the React public folder as a test image.
:: Change this path to any .jpg or .png file you have locally.
set TEST_IMAGE=..\dementia-detector-frontend\public\favicon.ico

if exist "%TEST_IMAGE%" (
    curl -s -X POST http://localhost:5000/predict -F "file=@%TEST_IMAGE%"
) else (
    echo  WARNING: Test image not found at %TEST_IMAGE%
    echo  Create a test.jpg in the backend folder and run:
    echo    curl -s -X POST http://localhost:5000/predict -F "file=@test.jpg"
)

echo.
echo  ─────────────────────────────────────────
echo.

:: ── Test 4: POST /predict with a proper JPG ──────────────────
echo [TEST 4] POST /predict - With test.jpg (if it exists)
echo  Sending request...
echo.

if exist "test.jpg" (
    curl -s -X POST http://localhost:5000/predict -F "file=@test.jpg"
) else (
    echo  Skipped: test.jpg not found in backend folder.
    echo  Place any .jpg file named test.jpg here to run this test.
)

echo.
echo  ─────────────────────────────────────────
echo.
echo  All tests complete.
echo  Press any key to close.
pause > nul
