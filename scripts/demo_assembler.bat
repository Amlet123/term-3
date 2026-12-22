@echo off
rem Демонстрация ассемблера: байты спецификации и ошибки
rem Запуск: scripts\demo_assembler.bat (из любой папки)
chcp 65001 >nul
setlocal
set PYTHONIOENCODING=utf-8
if not defined PYTHON set PYTHON=python
cd /d "%~dp0.."
set "OUT=%TEMP%\uvm_demo"
if exist "%OUT%" rmdir /s /q "%OUT%"
mkdir "%OUT%"

echo.
echo === Тесты из спецификации: байты и размер ===
%PYTHON% src/asm.py programs/spec_tests.yaml %OUT%/spec.bin --test
echo Код возврата: %errorlevel%

echo.
echo === Ошибка: Текст не является YAML ===
%PYTHON% src/asm.py programs/invalid/not_yaml.yaml %OUT%/x.bin
echo Код возврата: %errorlevel%

echo.
echo === Ошибка: Программа не список ===
%PYTHON% src/asm.py programs/invalid/not_list.yaml %OUT%/x.bin
echo Код возврата: %errorlevel%

echo.
echo === Ошибка: Пустая программа ===
%PYTHON% src/asm.py programs/invalid/empty.yaml %OUT%/x.bin
echo Код возврата: %errorlevel%

echo.
echo === Ошибка: Элементы не вида команда: число ===
%PYTHON% src/asm.py programs/invalid/not_pairs.yaml %OUT%/x.bin
echo Код возврата: %errorlevel%

echo.
echo === Ошибка: В элементе две команды ===
%PYTHON% src/asm.py programs/invalid/two_keys.yaml %OUT%/x.bin
echo Код возврата: %errorlevel%

echo.
echo === Ошибка: Неизвестные команды ===
%PYTHON% src/asm.py programs/invalid/unknown_command.yaml %OUT%/x.bin
echo Код возврата: %errorlevel%

echo.
echo === Ошибка: Операнд неверного типа ===
%PYTHON% src/asm.py programs/invalid/operand_type.yaml %OUT%/x.bin
echo Код возврата: %errorlevel%

echo.
echo === Ошибка: Операнд вне диапазона поля B ===
%PYTHON% src/asm.py programs/invalid/operand_range.yaml %OUT%/x.bin
echo Код возврата: %errorlevel%

echo.
echo === Исходный файл не найден ===
%PYTHON% src/asm.py programs/not_exists.yaml %OUT%/x.bin
echo Код возврата: %errorlevel%

echo.
echo === Нельзя записать результат (нет папки) ===
%PYTHON% src/asm.py programs/spec_tests.yaml %OUT%/no_dir/x.bin
echo Код возврата: %errorlevel%

echo.
echo === Неверные параметры командной строки ===
%PYTHON% src/asm.py --unknown
echo Код возврата: %errorlevel%

rmdir /s /q "%OUT%"
endlocal
