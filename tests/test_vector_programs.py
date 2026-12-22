"""Тесты тестовой задачи: поэлементный unary minus над вектором длины 10."""

import io
import json
import os
import unittest
from contextlib import redirect_stdout

import asm
import vm
from assembler import parse_program
from machine_code import encode
from tests.helpers import TempDirTestCase

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VECTOR_LENGTH = 10
NEGATION_COMMANDS = 3 * VECTOR_LENGTH

EXAMPLES = (
    ("vector_neg_1.yaml", 100, list(range(1, 11))),
    ("vector_neg_2.yaml", 200,
     [0, 5, -5, 1048575, -1048575, 7, -300, 0, 42, -1]),
    ("vector_neg_3.yaml", 2038,
     [3, 14, 15, 92, 653, 5897, 93238, 462643, 38327, 950288]),
)


def load_commands(name: str) -> list:
    """Читает программу из папки programs и разбирает её на команды."""
    with open(os.path.join(ROOT, "programs", name), encoding="utf-8") as handle:
        return parse_program(handle.read())


def execute(commands: list) -> vm.Machine:
    """Переводит команды в машинный код и выполняет их."""
    machine = vm.Machine(b"".join(encode(item) for item in commands))
    machine.run()
    return machine


class VectorProgramTests(unittest.TestCase):
    """Проверки трёх примеров программ."""

    def test_initial_vector(self):
        """До отрицания (без последних 30 команд) в памяти исходные данные."""
        for name, base, values in EXAMPLES:
            with self.subTest(program=name):
                commands = load_commands(name)
                machine = execute(commands[:-NEGATION_COMMANDS])
                self.assertEqual(machine.data[base:base + 10], values)

    def test_vector_is_negated_in_place(self):
        """После программы в исходном векторе стоят числа с обратным знаком."""
        for name, base, values in EXAMPLES:
            with self.subTest(program=name):
                machine = execute(load_commands(name))
                expected = [-value for value in values]
                self.assertEqual(machine.data[base:base + 10], expected)

    def test_other_memory_is_untouched(self):
        """Кроме вектора и вспомогательной ячейки 0 память остаётся нулевой."""
        for name, base, _ in EXAMPLES:
            with self.subTest(program=name):
                data = execute(load_commands(name)).data
                outside = data[1:base] + data[base + 10:]
                self.assertEqual(outside, [0] * len(outside))

    def test_each_element_is_processed_by_neg(self):
        """Конец программы: десять троек load_const, neg, write."""
        for name, base, _ in EXAMPLES:
            with self.subTest(program=name):
                tail = load_commands(name)[-NEGATION_COMMANDS:]
                for index in range(VECTOR_LENGTH):
                    load, neg, write = tail[3 * index:3 * index + 3]
                    self.assertEqual(
                        (load.operand, neg.operand, write.operand),
                        (index, base, base + index),
                    )

    def test_different_data(self):
        """Три примера действительно работают с разными данными."""
        self.assertEqual(len({tuple(values) for _, _, values in EXAMPLES}), 3)
        self.assertEqual(len({base for _, base, _ in EXAMPLES}), 3)


class DumpTests(TempDirTestCase):
    """Проверка полного пути: ассемблер, интерпретатор, JSON-дамп."""

    def run_example(self, name: str, base: int) -> dict:
        """Ассемблирует и выполняет программу, возвращает память из дампа."""
        folder = self.make_folder()
        binary = os.path.join(folder, "program.bin")
        dump = os.path.join(folder, "memory.dump.json")
        source = os.path.join(ROOT, "programs", name)
        argv = [binary, dump, "--range", str(base), str(base + 9)]
        with redirect_stdout(io.StringIO()):
            self.assertEqual(asm.main([source, binary]), asm.EXIT_OK)
            self.assertEqual(vm.main(argv), vm.EXIT_OK)
        with open(dump, encoding="utf-8") as handle:
            return json.load(handle)["memory"]

    def test_dump_matches_task(self):
        """Дамп содержит ровно 10 ячеек вектора с отрицанием исходных данных."""
        for name, base, values in EXAMPLES:
            with self.subTest(program=name):
                memory = self.run_example(name, base)
                self.assertEqual(len(memory), VECTOR_LENGTH)
                for index, value in enumerate(values):
                    self.assertEqual(memory[str(base + index)], -value)


if __name__ == "__main__":
    unittest.main()
