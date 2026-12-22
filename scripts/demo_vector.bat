@echo off
rem Тестовая задача: unary minus над вектором длины 10, три примера (этап 5)
rem Запуск: scripts\demo_vector.bat (из любой папки)
chcp 65001 >nul
setlocal
set PYTHONIOENCODING=utf-8
if not defined PYTHON set PYTHON=python
cd /d "%~dp0.."
set "OUT=%TEMP%\uvm_demo"
if exist "%OUT%" rmdir /s /q "%OUT%"
mkdir "%OUT%"

echo.
echo === Пример 1: ассемблер ===
%PYTHON% src/asm.py programs/vector_neg_1.yaml %OUT%/v1.bin
echo Код возврата: %errorlevel%

echo.
echo === Пример 1: интерпретатор, дамп вектора 100..109 ===
%PYTHON% src/vm.py %OUT%/v1.bin %OUT%/v1.dump.json --range 100 109
echo Код возврата: %errorlevel%

echo.
echo === Пример 1: дамп памяти (JSON) ===
type %OUT%\v1.dump.json

echo.
echo === Пример 2: ассемблер ===
%PYTHON% src/asm.py programs/vector_neg_2.yaml %OUT%/v2.bin
echo Код возврата: %errorlevel%

echo.
echo === Пример 2: интерпретатор, дамп вектора 200..209 ===
%PYTHON% src/vm.py %OUT%/v2.bin %OUT%/v2.dump.json --range 200 209
echo Код возврата: %errorlevel%

echo.
echo === Пример 2: дамп памяти (JSON) ===
type %OUT%\v2.dump.json

echo.
echo === Пример 3: ассемблер ===
%PYTHON% src/asm.py programs/vector_neg_3.yaml %OUT%/v3.bin
echo Код возврата: %errorlevel%

echo.
echo === Пример 3: интерпретатор, дамп вектора 2038..2047 ===
%PYTHON% src/vm.py %OUT%/v3.bin %OUT%/v3.dump.json --range 2038 2047
echo Код возврата: %errorlevel%

echo.
echo === Пример 3: дамп памяти (JSON) ===
type %OUT%\v3.dump.json

rmdir /s /q "%OUT%"
endlocal
