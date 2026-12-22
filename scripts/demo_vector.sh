#!/bin/sh
# Тестовая задача: unary minus над вектором длины 10, три примера (этап 5)
# Запуск: sh scripts/demo_vector.sh (из любой папки)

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
echo "=== Пример 1: ассемблер ==="
asm programs/vector_neg_1.yaml $OUT/v1.bin
echo "Код возврата: $?"

echo ""
echo "=== Пример 1: интерпретатор, дамп вектора 100..109 ==="
vm $OUT/v1.bin $OUT/v1.dump.json --range 100 109
echo "Код возврата: $?"

echo ""
echo "=== Пример 1: дамп памяти (JSON) ==="
cat $OUT/v1.dump.json

echo ""
echo "=== Пример 2: ассемблер ==="
asm programs/vector_neg_2.yaml $OUT/v2.bin
echo "Код возврата: $?"

echo ""
echo "=== Пример 2: интерпретатор, дамп вектора 200..209 ==="
vm $OUT/v2.bin $OUT/v2.dump.json --range 200 209
echo "Код возврата: $?"

echo ""
echo "=== Пример 2: дамп памяти (JSON) ==="
cat $OUT/v2.dump.json

echo ""
echo "=== Пример 3: ассемблер ==="
asm programs/vector_neg_3.yaml $OUT/v3.bin
echo "Код возврата: $?"

echo ""
echo "=== Пример 3: интерпретатор, дамп вектора 2038..2047 ==="
vm $OUT/v3.bin $OUT/v3.dump.json --range 2038 2047
echo "Код возврата: $?"

echo ""
echo "=== Пример 3: дамп памяти (JSON) ==="
cat $OUT/v3.dump.json
