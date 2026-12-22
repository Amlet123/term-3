@echo off
rem Демонстрация интерпретатора: copy_array, neg_demo и ошибки
rem Запуск: scripts\demo_vm.bat (из любой папки)
chcp 65001 >nul
setlocal
set PYTHONIOENCODING=utf-8
if not defined PYTHON set PYTHON=python
cd /d "%~dp0.."
set "OUT=%TEMP%\uvm_demo"
if exist "%OUT%" rmdir /s /q "%OUT%"
mkdir "%OUT%"

echo.
echo === Ассемблер и интерпретатор: программа neg_demo ===
%PYTHON% src/asm.py programs/neg_demo.yaml %OUT%/neg.bin
echo Код возврата: %errorlevel%

echo.
echo === Интерпретатор: выполнение, дамп памяти 5..19 ===
%PYTHON% src/vm.py %OUT%/neg.bin %OUT%/neg.dump.json --range 5 19
echo Код возврата: %errorlevel%

echo.
echo === Содержимое файла дампа (JSON) ===
type %OUT%\neg.dump.json

echo.
echo === Копирование массива: ассемблер ===
%PYTHON% src/asm.py programs/copy_array.yaml %OUT%/copy.bin

echo.
echo === Копирование массива: интерпретатор, дамп 10..24 ===
%PYTHON% src/vm.py %OUT%/copy.bin %OUT%/copy.dump.json --range 10 24
echo Код возврата: %errorlevel%

echo.
echo === Ошибка: файл не является машинным кодом ===
%PYTHON% src/vm.py programs/neg_demo.yaml %OUT%/x.dump.json --range 0 3
echo Код возврата: %errorlevel%

echo.
echo === Ошибка: двоичный файл не найден ===
%PYTHON% src/vm.py %OUT%/none.bin %OUT%/x.dump.json --range 0 3
echo Код возврата: %errorlevel%

echo.
echo === Ошибка: неверный диапазон адресов ===
%PYTHON% src/vm.py %OUT%/neg.bin %OUT%/x.dump.json --range 5 4
echo Код возврата: %errorlevel%

rmdir /s /q "%OUT%"
endlocal
