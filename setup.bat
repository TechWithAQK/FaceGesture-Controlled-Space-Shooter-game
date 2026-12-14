@echo off
echo ============================================
echo  Installing game dependencies...
echo ============================================
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
if errorlevel 1 py -m pip install -r requirements.txt
echo.
echo Done. Now double-click run.bat to play.
pause
