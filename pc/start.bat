@echo off
cd /d "%~dp0"
python -m pip install aiohttp cryptography
python server.py
pause
