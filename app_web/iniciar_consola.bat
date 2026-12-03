@echo off
chcp 65001 > nul
cd /d "%~dp0"
python consola_estadistica.py
pause
