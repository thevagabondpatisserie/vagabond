@echo off
rem Cai chuong trinh in bill bep Vagabond tren Windows. Bam dup de chay.
setlocal
set "NOI=%LOCALAPPDATA%\Programs\Python\Launcher\py.exe"
call :tim
if defined PY goto tai
echo Dang cai Python, cho khoang 2 phut...
winget install -e --id Python.Python.3.12 --scope user --accept-source-agreements --accept-package-agreements
call :tim
if defined PY goto tai
echo Chua cai duoc Python. Vao python.org tai Python 3 ve cai, roi bam dup lai tep nay.
pause
exit /b 1

:tai
curl.exe -fsSL -o "%TEMP%\in_bep_tram.py" https://raw.githubusercontent.com/thevagabondpatisserie/vagabond/main/cong_cu/in_bep/in_bep_tram.py
if errorlevel 1 (
  echo Chua tai duoc chuong trinh. Kiem tra mang roi bam dup lai tep nay.
  pause
  exit /b 1
)
"%PY%" -3 "%TEMP%\in_bep_tram.py" cai-dat
pause
exit /b 0

:tim
set "PY="
if exist "%NOI%" set "PY=%NOI%"
if not defined PY for %%P in (py.exe) do if not "%%~$PATH:P"=="" set "PY=%%~$PATH:P"
exit /b 0
