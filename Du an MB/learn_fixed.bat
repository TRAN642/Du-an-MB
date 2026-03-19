@echo off
set "PYTHON_PATH=C:\pinokio\bin\miniconda\python.exe"
if not exist "%PYTHON_PATH%" (
    echo [!] Khong tim thay Python tai %PYTHON_PATH%.
    echo Vui long kiem tra lai duong dan hoac cai dat Python.
    pause
    exit /b
)

echo =======================================================
echo Dang hoc tu thu vien hien tai...
echo =======================================================

"%PYTHON_PATH%" learn_all_folders.py

echo.
echo =======================================================
echo Da hoc xong! Ban co the mo file index.html de xem ket qua.
echo =======================================================
pause
