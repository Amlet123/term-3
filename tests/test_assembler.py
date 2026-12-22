"""Тесты модуля assembler: язык YAML и внутреннее представление."""

import unittest

import assembler
import isa
from isa import Instruction

SPEC_TESTS = (
    ("- load_const: 447", Instruction(7, 447)),
    ("- read: 150", Instruction(28, 150)),
    ("- write: 471", Instruction(78, 471)),
    ("- neg: 1021", Instruction(76, 1021)),
)


class SpecificationTests(unittest.TestCase):
    """Тесты из спецификации УВМ: поля A и B совпадают."""

    def test_each_command(self):
        """Каждая команда даёт поля A и B из спецификации."""
        for text, expected in SPEC_TESTS:
            with self.subTest(text=text):
                self.assertEqual(assembler.parse_program(text), [expected])

    def test_text_form_of_fields(self):
        """Поля и значения печатаются как в спецификации."""
        shown = [str(item) for _, item in SPEC_TESTS]
        self.assertEqual(
            shown,
            ["A=7, B=447", "A=28, B=150", "A=78, B=471", "A=76, B=1021"],
        )

    def test_whole_program_keeps_order(self):
        """Команды программы идут в исходном порядке."""
        text = "\n".join(line for line, _ in SPEC_TESTS)
        expected = [item for _, item in SPEC_TESTS]
        self.assertEqual(assembler.parse_program(text), expected)


class SyntaxTests(unittest.TestCase):
    """Проверки допустимых форм записи на YAML."""

    def test_comments_and_blank_lines(self):
        """Комментарии и пустые строки допустимы."""
        text = "# начало\n\n- read: 1  # чтение\n\n- write: 2\n"
        self.assertEqual(
            assembler.parse_program(text),
            [Instruction(28, 1), Instruction(78, 2)],
        )

    def test_flow_style(self):
        """Допустим и компактный стиль YAML."""
        text = "[{load_const: 5}, {neg: 0}]"
        self.assertEqual(
            assembler.parse_program(text),
            [Instruction(7, 5), Instruction(76, 0)],
        )

    def test_hex_and_binary_numbers(self):
        """YAML-числа в шестнадцатеричной и двоичной записи."""
        text = "- load_const: 0x1F\n- read: 0b101\n"
        self.assertEqual(
            assembler.parse_program(text),
            [Instruction(7, 31), Instruction(28, 5)],
        )

    def test_operand_boundaries(self):
        """Операнды 0 и наибольшее значение поля B допустимы."""
        for spec in isa.SPECS:
            for operand in (0, spec.operand_max):
                with self.subTest(spec=spec.mnemonic, operand=operand):
                    text = f"- {spec.mnemonic}: {operand}"
                    expected = [Instruction(spec.opcode, operand)]
                    self.assertEqual(assembler.parse_program(text), expected)


class ErrorTests(unittest.TestCase):
    """Проверки обработки ошибок в тексте программы."""

    def problems(self, text) -> list[str]:
        """Возвращает список проблем программы."""
        with self.assertRaises(assembler.AssemblerError) as context:
            assembler.parse_program(text)
        return context.exception.problems

    def test_not_yaml(self):
        """Текст не является YAML."""
        self.assertIn("некорректный YAML", self.problems("- load_const: [1")[0])

    def test_not_a_list_or_empty(self):
        """Программа должна быть непустым списком."""
        for text in ("load_const: 1", "", "# нет команд", "[]", "42"):
            with self.subTest(text=text):
                self.assertIn("непустым списком", self.problems(text)[0])

    def test_wrong_item_shape(self):
        """Элемент должен быть записью «команда: число»."""
        for text in ("- 42", "- read", "- {read: 1, write: 2}", "- [read, 1]"):
            with self.subTest(text=text):
                self.assertIn("ожидалась запись", self.problems(text)[0])

    def test_unknown_command(self):
        """Неизвестная команда называется в сообщении."""
        problem = self.problems("- mov: 1")[0]
        self.assertIn("неизвестная команда 'mov'", problem)
        self.assertIn("load_const", problem)

    def test_operand_type(self):
        """Операнд должен быть целым числом."""
        for operand in ('"5"', "1.5", "true", "null", "[1]"):
            with self.subTest(operand=operand):
                problem = self.problems(f"- read: {operand}")[0]
                self.assertIn("целым числом", problem)

    def test_operand_range(self):
        """Операнд вне диапазона поля B."""
        for spec in isa.SPECS:
            for operand in (-1, spec.operand_max + 1):
                with self.subTest(spec=spec.mnemonic, operand=operand):
                    problem = self.problems(f"- {spec.mnemonic}: {operand}")[0]
                    self.assertIn("вне диапазона", problem)

    def test_all_problems_with_numbers(self):
        """Все ошибки выводятся сразу, с номерами команд."""
        text = "- read: 1\n- mov: 2\n- write: 5000\n- neg: x\n"
        problems = self.problems(text)
        self.assertEqual(len(problems), 3)
        self.assertTrue(problems[0].startswith("команда 2:"))
        self.assertTrue(problems[1].startswith("команда 3:"))
        self.assertTrue(problems[2].startswith("команда 4:"))


if __name__ == "__main__":
    unittest.main()
