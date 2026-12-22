"""Тесты модуля machine_code: перевод команд в байты."""

import unittest

import isa
import machine_code
from isa import Instruction

SPEC_BYTES = (
    (Instruction(7, 447), [0x87, 0xDF, 0x00, 0x00]),
    (Instruction(28, 150), [0x1C, 0x4B, 0x00]),
    (Instruction(78, 471), [0xCE, 0xEB, 0x00]),
    (Instruction(76, 1021), [0xCC, 0xFE, 0x01]),
)


class SpecificationTests(unittest.TestCase):
    """Тесты из спецификации УВМ: последовательности байт совпадают."""

    def test_each_command(self):
        """Каждая команда даёт байты из спецификации."""
        for instruction, expected in SPEC_BYTES:
            with self.subTest(instruction=str(instruction)):
                self.assertEqual(
                    list(machine_code.encode(instruction)), expected
                )

    def test_text_form_of_bytes(self):
        """Байты печатаются в том же виде, что и в спецификации."""
        shown = [
            machine_code.format_bytes(machine_code.encode(item))
            for item, _ in SPEC_BYTES
        ]
        self.assertEqual(
            shown,
            [
                "0x87, 0xDF, 0x00, 0x00",
                "0x1C, 0x4B, 0x00",
                "0xCE, 0xEB, 0x00",
                "0xCC, 0xFE, 0x01",
            ],
        )


class EncodeTests(unittest.TestCase):
    """Проверки устройства машинного кода."""

    def test_sizes(self):
        """Размер команды 4 байта для load_const и 3 для остальных."""
        for spec in isa.SPECS:
            with self.subTest(spec=spec.mnemonic):
                data = machine_code.encode(Instruction(spec.opcode, 0))
                self.assertEqual(len(data), spec.size)

    def test_opcode_is_in_low_seven_bits(self):
        """Код операции A лежит в битах 0-6 первого байта."""
        for spec in isa.SPECS:
            with self.subTest(spec=spec.mnemonic):
                data = machine_code.encode(Instruction(spec.opcode, 0))
                self.assertEqual(data[0], spec.opcode)

    def test_operand_starts_at_bit_seven(self):
        """Младший бит поля B это старший бит первого байта."""
        data = machine_code.encode(Instruction(7, 1))
        self.assertEqual(list(data), [0x87, 0x00, 0x00, 0x00])
        data = machine_code.encode(Instruction(7, 2))
        self.assertEqual(list(data), [0x07, 0x01, 0x00, 0x00])

    def test_maximum_operands(self):
        """Наибольший операнд занимает всё поле B и не задевает лишние биты."""
        for spec in isa.SPECS:
            with self.subTest(spec=spec.mnemonic):
                data = machine_code.encode(
                    Instruction(spec.opcode, spec.operand_max)
                )
                word = int.from_bytes(data, "little")
                used = isa.OPCODE_BITS + spec.operand_bits
                self.assertEqual(word >> used, 0)
                self.assertEqual(word >> isa.OPCODE_BITS, spec.operand_max)

    def test_little_endian_order(self):
        """Младший байт идёт первым."""
        data = machine_code.encode(Instruction(7, 0xFFFFF))
        self.assertEqual(list(data), [0x87, 0xFF, 0xFF, 0x07])

    def test_invalid_instructions(self):
        """Неизвестный код операции и слишком большой операнд."""
        for instruction in (Instruction(99, 0), Instruction(28, 2048),
                            Instruction(28, -1)):
            with self.subTest(instruction=str(instruction)):
                with self.assertRaises(machine_code.EncodeError):
                    machine_code.encode(instruction)

    def test_format_empty(self):
        """Пустые данные дают пустую строку."""
        self.assertEqual(machine_code.format_bytes(b""), "")


class DecodeTests(unittest.TestCase):
    """Проверки чтения команд из машинного кода."""

    def test_specification_bytes(self):
        """Байты из спецификации дают поля A и B и размер команды."""
        for instruction, data in SPEC_BYTES:
            with self.subTest(instruction=str(instruction)):
                result = machine_code.decode(bytes(data))
                self.assertEqual(result, (instruction, len(data)))

    def test_round_trip(self):
        """Кодирование и чтение возвращают исходную команду."""
        for spec in isa.SPECS:
            for operand in (0, 1, spec.operand_max // 2, spec.operand_max):
                with self.subTest(spec=spec.mnemonic, operand=operand):
                    original = Instruction(spec.opcode, operand)
                    data = machine_code.encode(original)
                    self.assertEqual(
                        machine_code.decode(data), (original, spec.size)
                    )

    def test_reading_by_offset(self):
        """Команды читаются одна за другой по смещению."""
        code = b"".join(bytes(data) for _, data in SPEC_BYTES)
        offset = 0
        found = []
        while offset < len(code):
            instruction, size = machine_code.decode(code, offset)
            found.append(instruction)
            offset += size
        self.assertEqual(found, [item for item, _ in SPEC_BYTES])

    def test_unknown_opcode(self):
        """Неизвестный код операции."""
        with self.assertRaisesRegex(machine_code.DecodeError, "A=99"):
            machine_code.decode(bytes([99, 0, 0]))

    def test_truncated_command(self):
        """Команда обрезана в конце программы."""
        with self.assertRaisesRegex(machine_code.DecodeError, "обрезана"):
            machine_code.decode(bytes([0x87, 0xDF]))

    def test_unused_bits_must_be_zero(self):
        """Ненулевые неиспользуемые биты считаются ошибкой."""
        with self.assertRaisesRegex(machine_code.DecodeError, "неиспольз"):
            machine_code.decode(bytes([0x1C, 0x4B, 0x80]))

    def test_offset_outside_program(self):
        """Смещение за концом программы."""
        for offset in (0, 5):
            with self.subTest(offset=offset):
                with self.assertRaises(machine_code.DecodeError):
                    machine_code.decode(b"", offset)
        with self.assertRaises(machine_code.DecodeError):
            machine_code.decode(bytes([28, 0, 0]), 3)


if __name__ == "__main__":
    unittest.main()
