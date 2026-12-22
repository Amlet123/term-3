#!/bin/sh
# Демонстрация интерпретатора: copy_array, neg_demo и ошибки
# Запуск: sh scripts/demo_vm.sh (из любой папки)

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
echo "=== Ассемблер и интерпретатор: программа neg_demo ==="
asm programs/neg_demo.yaml $OUT/neg.bin
echo "Код возврата: $?"

echo ""
echo "=== Интерпретатор: выполнение, дамп памяти 5..19 ==="
vm $OUT/neg.bin $OUT/neg.dump.json --range 5 19
echo "Код возврата: $?"

echo ""
echo "=== Содержимое файла дампа (JSON) ==="
cat $OUT/neg.dump.json

echo ""
echo "=== Копирование массива: ассемблер ==="
asm programs/copy_array.yaml $OUT/copy.bin

echo ""
echo "=== Копирование массива: интерпретатор, дамп 10..24 ==="
vm $OUT/copy.bin $OUT/copy.dump.json --range 10 24
echo "Код возврата: $?"

echo ""
echo "=== Ошибка: файл не является машинным кодом ==="
vm programs/neg_demo.yaml $OUT/x.dump.json --range 0 3
echo "Код возврата: $?"

echo ""
echo "=== Ошибка: двоичный файл не найден ==="
vm $OUT/none.bin $OUT/x.dump.json --range 0 3
echo "Код возврата: $?"

echo ""
echo "=== Ошибка: неверный диапазон адресов ==="
vm $OUT/neg.bin $OUT/x.dump.json --range 5 4
echo "Код возврата: $?"
