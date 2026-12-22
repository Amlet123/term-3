"""Система команд учебной виртуальной машины (УВМ), вариант 5."""

from dataclasses import dataclass

OPCODE_BITS = 7
OPCODE_MASK = (1 << OPCODE_BITS) - 1


@dataclass(frozen=True)
class Spec:
    """Описание команды: мнемоника, код операции (поле A) и формат поля B.

    size: размер команды в байтах, operand_bits: ширина поля B в битах.
    """

    mnemonic: str
    opcode: int
    size: int
    operand_bits: int

    @property
    def operand_max(self) -> int:
        """Наибольшее значение, помещающееся в поле B."""
        return (1 << self.operand_bits) - 1


@dataclass(frozen=True)
class Instruction:
    """Команда во внутреннем представлении: поля A и B."""

    opcode: int
    operand: int

    def __str__(self) -> str:
        """Показывает поля так же, как тесты в спецификации: A=7, B=447."""
        return f"A={self.opcode}, B={self.operand}"


LOAD_CONST = Spec("load_const", opcode=7, size=4, operand_bits=20)
READ = Spec("read", opcode=28, size=3, operand_bits=11)
WRITE = Spec("write", opcode=78, size=3, operand_bits=11)
NEG = Spec("neg", opcode=76, size=3, operand_bits=13)

SPECS = (LOAD_CONST, READ, WRITE, NEG)
BY_MNEMONIC = {spec.mnemonic: spec for spec in SPECS}
BY_OPCODE = {spec.opcode: spec for spec in SPECS}
