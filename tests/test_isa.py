"""Тесты модуля isa: описание системы команд."""

import unittest

import isa

SPECIFICATION = (
    ("load_const", 7, 4, 20),
    ("read", 28, 3, 11),
    ("write", 78, 3, 11),
    ("neg", 76, 3, 13),
)


class SpecTests(unittest.TestCase):
    """Проверки соответствия описания команд спецификации."""

    def test_formats(self):
        """Код операции, размер и ширина поля B как в спецификации."""
        for mnemonic, opcode, size, bits in SPECIFICATION:
            with self.subTest(mnemonic=mnemonic):
                spec = isa.BY_MNEMONIC[mnemonic]
                self.assertEqual(spec.opcode, opcode)
                self.assertEqual(spec.size, size)
                self.assertEqual(spec.operand_bits, bits)

    def test_operand_limits(self):
        """Наибольшее значение поля B."""
        self.assertEqual(isa.LOAD_CONST.operand_max, 1048575)
        self.assertEqual(isa.READ.operand_max, 2047)
        self.assertEqual(isa.WRITE.operand_max, 2047)
        self.assertEqual(isa.NEG.operand_max, 8191)

    def test_lookups_are_consistent(self):
        """Поиск по имени и по коду операции даёт одни и те же команды."""
        self.assertEqual(len(isa.SPECS), len(SPECIFICATION))
        for spec in isa.SPECS:
            self.assertIs(isa.BY_MNEMONIC[spec.mnemonic], spec)
            self.assertIs(isa.BY_OPCODE[spec.opcode], spec)

    def test_fields_fit_into_command(self):
        """Поля A и B помещаются в размер команды."""
        for spec in isa.SPECS:
            with self.subTest(mnemonic=spec.mnemonic):
                used = isa.OPCODE_BITS + spec.operand_bits
                self.assertLessEqual(used, spec.size * 8)

    def test_opcodes_fit_into_seven_bits(self):
        """Код операции занимает биты 0-6."""
        for spec in isa.SPECS:
            self.assertEqual(spec.opcode & isa.OPCODE_MASK, spec.opcode)


class InstructionTests(unittest.TestCase):
    """Проверки внутреннего представления команды."""

    def test_text_form(self):
        """Команда печатается как в тестах спецификации."""
        self.assertEqual(str(isa.Instruction(7, 447)), "A=7, B=447")

    def test_equality(self):
        """Команды сравниваются по значениям полей."""
        self.assertEqual(isa.Instruction(28, 150), isa.Instruction(28, 150))
        self.assertNotEqual(isa.Instruction(28, 150), isa.Instruction(28, 151))


if __name__ == "__main__":
    unittest.main()
