"""Тесты модуля asm: командная строка ассемблера."""

import io
import os
import unittest
from contextlib import redirect_stderr, redirect_stdout

import asm
from tests.helpers import TempDirTestCase

SPEC_PROGRAM = "- load_const: 447\n- read: 150\n- write: 471\n- neg: 1021\n"
SPEC_BINARY = bytes(
    [0x87, 0xDF, 0x00, 0x00, 0x1C, 0x4B, 0x00,
     0xCE, 0xEB, 0x00, 0xCC, 0xFE, 0x01]
)


class ParseArgsTests(unittest.TestCase):
    """Проверки разбора командной строки."""

    def test_paths_and_flag(self):
        """Два пути и режим тестирования."""
        args = asm.parse_args(["in.yaml", "out.bin", "--test"])
        self.assertEqual((args.source, args.output), ("in.yaml", "out.bin"))
        self.assertTrue(args.test)

    def test_test_mode_is_off_by_default(self):
        """Без флага режим тестирования выключен."""
        self.assertFalse(asm.parse_args(["in.yaml", "out.bin"]).test)

    def test_invalid_args_exit_with_code_2(self):
        """Не хватает путей, неизвестный параметр, сокращение флага."""
        for argv in ([], ["in.yaml"], ["a", "b", "--bad"], ["a", "b", "--te"]):
            with self.subTest(argv=argv):
                with redirect_stderr(io.StringIO()):
                    with self.assertRaises(SystemExit) as context:
                        asm.parse_args(argv)
                self.assertEqual(context.exception.code, 2)


class MainTests(TempDirTestCase):
    """Проверки запуска целиком."""

    def run_main(self, text, *flags, output=None):
        """Запускает ассемблер, возвращает код, потоки и путь к результату."""
        source = self.write_file(text)
        output = output or os.path.join(self.make_folder(), "result.bin")
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = asm.main([source, output, *flags])
        return code, out.getvalue(), err.getvalue(), output

    def test_binary_file_matches_specification(self):
        """Файл содержит байты из спецификации подряд."""
        code, _, err, output = self.run_main(SPEC_PROGRAM)
        self.assertEqual(code, asm.EXIT_OK)
        self.assertEqual(err, "")
        with open(output, "rb") as handle:
            self.assertEqual(handle.read(), SPEC_BINARY)

    def test_size_is_printed(self):
        """Размер двоичного файла в байтах выводится всегда."""
        _, out, _, _ = self.run_main(SPEC_PROGRAM)
        self.assertEqual(out, "Размер двоичного файла: 13 байт\n")

    def test_test_mode_prints_bytes(self):
        """В режиме тестирования печатаются байты каждой команды."""
        code, out, _, _ = self.run_main(SPEC_PROGRAM, "--test")
        self.assertEqual(code, asm.EXIT_OK)
        self.assertEqual(
            out.splitlines(),
            [
                "0x87, 0xDF, 0x00, 0x00",
                "0x1C, 0x4B, 0x00",
                "0xCE, 0xEB, 0x00",
                "0xCC, 0xFE, 0x01",
                "Размер двоичного файла: 13 байт",
            ],
        )

    def test_shipped_spec_program(self):
        """Готовая программа spec_tests.yaml даёт байты спецификации."""
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        source = os.path.join(root, "programs", "spec_tests.yaml")
        output = os.path.join(self.make_folder(), "spec.bin")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(asm.main([source, output]), asm.EXIT_OK)
        with open(output, "rb") as handle:
            self.assertEqual(handle.read(), SPEC_BINARY)

    def test_existing_output_is_overwritten(self):
        """Существующий двоичный файл перезаписывается."""
        output = self.write_file("старое содержимое", "result.bin")
        self.run_main(SPEC_PROGRAM, output=output)
        with open(output, "rb") as handle:
            self.assertEqual(handle.read(), SPEC_BINARY)

    def test_source_errors_do_not_create_output(self):
        """Ошибки программы: код 1, двоичный файл не создаётся."""
        code, out, err, output = self.run_main("- mov: 1\n- read: -5\n")
        self.assertEqual(code, asm.EXIT_SOURCE_ERROR)
        self.assertEqual(out, "")
        self.assertIn("команда 1: неизвестная команда", err)
        self.assertIn("команда 2: операнд -5", err)
        self.assertFalse(os.path.exists(output))

    def test_missing_source_file(self):
        """Отсутствующий исходный файл: код 3."""
        path = os.path.join(self.make_folder(), "none.yaml")
        err = io.StringIO()
        with redirect_stderr(err):
            code = asm.main([path, "result.bin"])
        self.assertEqual(code, asm.EXIT_FILE_ERROR)
        self.assertIn("не удалось прочитать", err.getvalue())

    def test_output_in_missing_folder(self):
        """Папки для результата нет: код 3, сообщение о записи."""
        output = os.path.join(self.make_folder(), "no_dir", "result.bin")
        code, _, err, _ = self.run_main(SPEC_PROGRAM, output=output)
        self.assertEqual(code, asm.EXIT_FILE_ERROR)
        self.assertIn("не удалось записать", err)

    def test_bom_and_wrong_encoding(self):
        """Файл с BOM читается, файл не в UTF-8 даёт код 3."""
        source = self.write_file(SPEC_PROGRAM, encoding="utf-8-sig")
        output = os.path.join(self.make_folder(), "result.bin")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(asm.main([source, output]), asm.EXIT_OK)
        bad = self.write_file(SPEC_PROGRAM, "bad.yaml", "utf-16")
        with redirect_stderr(io.StringIO()):
            self.assertEqual(asm.main([bad, output]), asm.EXIT_FILE_ERROR)


if __name__ == "__main__":
    unittest.main()
