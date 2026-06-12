@echo off
cls

echo =========================
echo  PROCESAMIENTO DIAN
echo =========================
echo.

cd /d %~dp0

python main_process.py

echo.
echo =========================
echo  TERMINADO
echo =========================
pause