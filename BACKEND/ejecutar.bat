@echo off
title DIAN AUTOMATIZADOR

cd /d %~dp0

echo =========================
echo  INICIANDO SISTEMA DIAN
echo =========================

python main.py

echo.
echo =========================
echo  TERMINADO
echo =========================
pause