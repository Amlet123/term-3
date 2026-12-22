"""Машинный код УВМ: перевод команд в байты и обратно."""

from isa import BY_OPCODE, OPCODE_BITS, OPCODE_MASK, Instruction

BYTE_ORDER = "little"
MIN_OPERAND = 0


class EncodeError(Exception):
    """Команду с такими полями нельзя записать в машинный код."""


class DecodeError(Exception):
    """Байты не удалось прочитать как команду."""


def encode(instruction: Instruction) -> bytes:
    """Переводит команду в байты: A в битах 0-6, B выше, младший байт первым."""
    spec = BY_OPCODE.get(instruction.opcode)
    if spec is None:
        raise EncodeError(f"неизвестный код операции A={instruction.opcode}")
    if not MIN_OPERAND <= instruction.operand <= spec.operand_max:
        raise EncodeError(
            f"операнд B={instruction.operand} не помещается в поле B команды "
            f"{spec.mnemonic} (0..{spec.operand_max})"
        )
    word = instruction.opcode | (instruction.operand << OPCODE_BITS)
    return word.to_bytes(spec.size, BYTE_ORDER)


def decode(code: bytes, offset: int = 0) -> tuple[Instruction, int]:
    """Читает команду из машинного кода по смещению в байтах.

    Возвращает команду в виде полей A и B и её размер в байтах.
    """
    if offset >= len(code):
        raise DecodeError(f"смещение {offset} за пределами программы")
    opcode = code[offset] & OPCODE_MASK
    spec = BY_OPCODE.get(opcode)
    if spec is None:
        raise DecodeError(f"неизвестный код операции A={opcode}")
    chunk = code[offset:offset + spec.size]
    if len(chunk) < spec.size:
        raise DecodeError(
            f"команда {spec.mnemonic} обрезана: нужно {spec.size} байт, "
            f"осталось {len(chunk)}"
        )
    word = int.from_bytes(chunk, BYTE_ORDER)
    if word >> (OPCODE_BITS + spec.operand_bits):
        raise DecodeError(
            f"в команде {spec.mnemonic} заняты неиспользуемые биты"
        )
    operand = (word >> OPCODE_BITS) & spec.operand_max
    return Instruction(opcode, operand), spec.size


def format_bytes(data: bytes) -> str:
    """Показывает байты как в тестах спецификации: 0x87, 0xDF, 0x00, 0x00."""
    return ", ".join(f"0x{byte:02X}" for byte in data)
