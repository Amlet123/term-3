#!/bin/sh
# Демонстрация ассемблера: байты спецификации и ошибки
# Запуск: sh scripts/demo_assembler.sh (из любой папки)

PYTHON="${PYTHON:-python3}"
cd "$(dirname "$0")/.." || exit 1
OUT="$(mktemp -d)"
trap 'rm -rf "$OUT"' EXIT

asm() {
    "$PYTHON" src/asm.py "$@"
}

vm() {
    "$PYTHON" src/vm.py "$@"
}

echo ""
echo "=== Тесты из спецификации: байты и размер ==="
asm programs/spec_tests.yaml $OUT/spec.bin --test
echo "Код возврата: $?"

echo ""
echo "=== Ошибка: Текст не является YAML ==="
asm programs/invalid/not_yaml.yaml $OUT/x.bin
echo "Код возврата: $?"

echo ""
echo "=== Ошибка: Программа не список ==="
asm programs/invalid/not_list.yaml $OUT/x.bin
echo "Код возврата: $?"

echo ""
echo "=== Ошибка: Пустая программа ==="
asm programs/invalid/empty.yaml $OUT/x.bin
echo "Код возврата: $?"

echo ""
echo "=== Ошибка: Элементы не вида команда: число ==="
asm programs/invalid/not_pairs.yaml $OUT/x.bin
echo "Код возврата: $?"

echo ""
echo "=== Ошибка: В элементе две команды ==="
asm programs/invalid/two_keys.yaml $OUT/x.bin
echo "Код возврата: $?"

echo ""
echo "=== Ошибка: Неизвестные команды ==="
asm programs/invalid/unknown_command.yaml $OUT/x.bin
echo "Код возврата: $?"

echo ""
echo "=== Ошибка: Операнд неверного типа ==="
asm programs/invalid/operand_type.yaml $OUT/x.bin
echo "Код возврата: $?"

echo ""
echo "=== Ошибка: Операнд вне диапазона поля B ==="
asm programs/invalid/operand_range.yaml $OUT/x.bin
echo "Код возврата: $?"

echo ""
echo "=== Исходный файл не найден ==="
asm programs/not_exists.yaml $OUT/x.bin
echo "Код возврата: $?"

echo ""
echo "=== Нельзя записать результат (нет папки) ==="
asm programs/spec_tests.yaml $OUT/no_dir/x.bin
echo "Код возврата: $?"

echo ""
echo "=== Неверные параметры командной строки ==="
asm --unknown
echo "Код возврата: $?"
