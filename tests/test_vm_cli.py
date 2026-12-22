"""Тесты модуля vm: дамп памяти и командная строка интерпретатора."""

import io
import json
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout

import vm
from tests.helpers import TempDirTestCase, assemble

COPY_PROGRAM = (
    "- load_const: 11\n- write: 10\n- load_const: 22\n- write: 11\n"
    "- read: 10\n- write: 20\n- read: 11\n- write: 21\n"
)


class DumpTests(unittest.TestCase):
    """Проверки дампа памяти."""

    def test_dump_content(self):
        """Дамп содержит диапазон и значения ячеек по адресам."""
        machine = vm.Machine(assemble("- load_const: 5\n- write: 3\n"))
        machine.run()
        self.assertEqual(
            vm.build_dump(machine, 2, 4),
            {"range": {"first": 2, "last": 4},
             "memory": {"2": 0, "3": 5, "4": 0}},
        )

    def test_single_cell(self):
        """Диапазон из одного адреса."""
        dump = vm.build_dump(vm.Machine(b""), 7, 7)
        self.assertEqual(dump["memory"], {"7": 0})

    def test_whole_memory_edges(self):
        """Первая и последняя ячейки памяти данных входят в дамп."""
        last = vm.DATA_MEMORY_SIZE - 1
        dump = vm.build_dump(vm.Machine(b""), 0, last)
        self.assertEqual(len(dump["memory"]), vm.DATA_MEMORY_SIZE)

    def test_range_check(self):
        """Допустимые и недопустимые диапазоны."""
        last = vm.DATA_MEMORY_SIZE - 1
        for first, end in ((0, 0), (0, last), (10, 20)):
            with self.subTest(first=first, end=end):
                self.assertIsNone(vm.check_range(first, end))
        for first, end in ((-1, 5), (5, 4), (0, last + 1)):
            with self.subTest(first=first, end=end):
                self.assertIn("неверен", vm.check_range(first, end))


class ParseArgsTests(unittest.TestCase):
    """Проверки разбора командной строки."""

    def test_valid_arguments(self):
        """Файлы и диапазон адресов."""
        args = vm.parse_args(["p.bin", "d.json", "--range", "10", "24"])
        self.assertEqual((args.program, args.dump), ("p.bin", "d.json"))
        self.assertEqual(args.range, [10, 24])

    def test_invalid_arguments_exit_with_code_2(self):
        """Нет диапазона, не числа, неверный диапазон, неизвестный параметр."""
        cases = (
            ["p.bin", "d.json"],
            ["p.bin", "d.json", "--range", "1"],
            ["p.bin", "d.json", "--range", "a", "b"],
            ["p.bin", "d.json", "--range", "5", "4"],
            ["p.bin", "d.json", "--range", "0", "99999"],
            ["p.bin", "d.json", "--range", "0", "1", "--bad"],
            ["p.bin", "d.json", "--ra", "0", "1"],
        )
        for argv in cases:
            with self.subTest(argv=argv):
                with redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as context:
                        vm.parse_args(argv)
                self.assertEqual(context.exception.code, 2)


class MainTests(TempDirTestCase):
    """Проверки запуска целиком."""

    def prepare(self, code: bytes):
        """Записывает двоичный файл, возвращает пути к нему и к дампу."""
        folder = self.make_folder()
        program = os.path.join(folder, "program.bin")
        with open(program, "wb") as handle:
            handle.write(code)
        return program, os.path.join(folder, "memory.dump.json")

    def run_main(self, program, dump, first=10, last=21):
        """Запускает интерпретатор, возвращает код и потоки."""
        out, err = io.StringIO(), io.StringIO()
        argv = [program, dump, "--range", str(first), str(last)]
        with redirect_stdout(out), redirect_stderr(err):
            code = vm.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_program_is_executed_and_dump_written(self):
        """Программа выполняется, JSON-дамп содержит результат."""
        program, dump = self.prepare(assemble(COPY_PROGRAM))
        code, out, err = self.run_main(program, dump)
        self.assertEqual(code, vm.EXIT_OK)
        self.assertEqual(err, "")
        with open(dump, encoding="utf-8") as handle:
            memory = json.load(handle)["memory"]
        self.assertEqual(memory["10"], 11)
        self.assertEqual(memory["21"], 22)
        self.assertEqual(memory["15"], 0)
        self.assertIn("Выполнено команд: 8", out)
        self.assertIn("Аккумулятор: 22", out)

    def test_dump_is_valid_json(self):
        """Дамп читается как JSON и сохраняет диапазон."""
        program, dump = self.prepare(assemble("- load_const: 1\n"))
        self.run_main(program, dump, 0, 2)
        with open(dump, encoding="utf-8") as handle:
            data = json.load(handle)
        self.assertEqual(data["range"], {"first": 0, "last": 2})
        self.assertEqual(list(data["memory"]), ["0", "1", "2"])

    def test_shipped_copy_array_program(self):
        """Готовая программа copy_array.yaml копирует массив."""
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "programs", "copy_array.yaml"),
                  encoding="utf-8") as handle:
            code = assemble(handle.read())
        program, dump = self.prepare(code)
        status, _, _ = self.run_main(program, dump, 10, 24)
        self.assertEqual(status, vm.EXIT_OK)
        with open(dump, encoding="utf-8") as handle:
            memory = json.load(handle)["memory"]
        source = [memory[str(address)] for address in range(10, 15)]
        copy = [memory[str(address)] for address in range(20, 25)]
        self.assertEqual(source, [11, 22, 33, 44, 55])
        self.assertEqual(copy, source)

    def test_shipped_neg_demo_program(self):
        """Дамп программы neg_demo.yaml содержит результаты вычислений."""
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "programs", "neg_demo.yaml"),
                  encoding="utf-8") as handle:
            code = assemble(handle.read())
        program, dump = self.prepare(code)
        status, _, _ = self.run_main(program, dump, 5, 19)
        self.assertEqual(status, vm.EXIT_OK)
        with open(dump, encoding="utf-8") as handle:
            memory = json.load(handle)["memory"]
        results = [memory[str(address)] for address in range(15, 20)]
        self.assertEqual(results, [-100, -7, 0, -1048575, 100])

    def test_missing_program_file(self):
        """Отсутствующий двоичный файл: код 3."""
        folder = self.make_folder()
        code, _, err = self.run_main(
            os.path.join(folder, "none.bin"), os.path.join(folder, "d.json")
        )
        self.assertEqual(code, vm.EXIT_FILE_ERROR)
        self.assertIn("не удалось прочитать", err)

    def test_dump_in_missing_folder(self):
        """Нельзя записать дамп: код 3."""
        program, _ = self.prepare(assemble("- load_const: 1\n"))
        dump = os.path.join(self.make_folder(), "no_dir", "d.json")
        code, _, err = self.run_main(program, dump)
        self.assertEqual(code, vm.EXIT_FILE_ERROR)
        self.assertIn("не удалось записать", err)

    def test_corrupted_program(self):
        """Повреждённая программа: код 1, дамп не создаётся."""
        program, dump = self.prepare(bytes([99, 0, 0]))
        code, out, err = self.run_main(program, dump)
        self.assertEqual(code, vm.EXIT_PROGRAM_ERROR)
        self.assertEqual(out, "")
        self.assertIn("Ошибка выполнения: команда 1 (смещение 0)", err)
        self.assertFalse(os.path.exists(dump))


if __name__ == "__main__":
    unittest.main()
