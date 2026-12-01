@echo off
setlocal
python -m src %*
exit /b %ERRORLEVEL%
