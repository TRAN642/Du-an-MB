@echo off
echo =======================================================
echo Dang doc tat ca thu muc tu Desktop (MB tham khao Anti)
echo =======================================================

IF NOT EXIST "venv" (
    echo [!] Khong tim thay thu muc venv. Dang cai dat moi truong...
    call setup.bat
)

call venv\Scripts\activate.bat
python learn_all_folders.py

echo.
echo =======================================================
echo Hoan tat viec hoc tu cac thu muc!
echo =======================================================
pause
