@echo off
cd /d "%~dp0"
set PY="%USERPROFILE%\anaconda3\python.exe"
%PY% -m pip install --quiet pyads pytest
%PY% -m pytest -v > resultats_essais.txt 2>&1
type resultats_essais.txt
pause
