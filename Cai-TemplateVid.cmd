@echo off
chcp 65001 >nul
pushd "%~dp0." || exit /b 1
python -B "%~dp0skills\templatevid\install.py" --project .
if errorlevel 1 echo Can Python 3.10 tro len. Kiem tra thong bao o tren.
popd
pause
