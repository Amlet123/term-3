"""Интерпретатор УВМ: память, цикл выполнения, дамп памяти."""

import argparse
import json
import sys
from dataclasses import dataclass, field
from typing import Callable, Optional

from files import FileError, read_bytes, write_text
from isa import BY_OPCODE, LOAD_CONST, NEG, READ, WRITE, Instruction
from machine_code import DecodeError, decode

DATA_MEMORY_SIZE = 8192
CODE_MEMORY_SIZE = 65536
MIN_ADDRESS = 0
EXIT_OK = 0
EXIT_PROGRAM_ERROR = 1
EXIT_FILE_ERROR = 3


class MachineError(Exception):
    """Ошибка выполнения программы на УВМ."""


@dataclass
class Machine:
    """Состояние УВМ: память команд, память данных, аккумулятор и счётчик.

    code: память команд (только чтение), data: память данных (ячейки),
    counter: смещение следующей команды в памяти команд в байтах.
    """

    code: bytes
    data: list = field(default_factory=lambda: [0] * DATA_MEMORY_SIZE)
    accumulator: int = 0
    counter: int = 0
    executed: int = 0

    def __post_init__(self) -> None:
        """Проверяет, что программа помещается в память команд."""
        if len(self.code) > CODE_MEMORY_SIZE:
            raise MachineError(
                f"программа занимает {len(self.code)} байт, а память команд "
                f"вмещает {CODE_MEMORY_SIZE}"
            )

    def check_address(self, address: int) -> int:
        """Проверяет адрес ячейки памяти данных и возвращает его."""
        if not MIN_ADDRESS <= address < DATA_MEMORY_SIZE:
            raise MachineError(
                f"адрес {address} вне памяти данных "
                f"({MIN_ADDRESS}..{DATA_MEMORY_SIZE - 1})"
            )
        return address

    def step(self) -> None:
        """Выполняет одну команду: чтение, перевод в поля A и B, действие."""
        try:
            instruction, size = decode(self.code, self.counter)
            handler = HANDLERS.get(instruction.opcode)
            if handler is None:
                name = BY_OPCODE[instruction.opcode].mnemonic
                raise MachineError(f"команда {name} не поддерживается")
            handler(self, instruction)
        except (DecodeError, MachineError) as error:
            raise MachineError(
                f"команда {self.executed + 1} (смещение {self.counter}): "
                f"{error}"
            ) from error
        self.counter += size
        self.executed += 1

    def run(self) -> None:
        """Выполняет программу до конца памяти команд."""
        while self.counter < len(self.code):
            self.step()


def execute_load_const(machine: Machine, instruction: Instruction) -> None:
    """load_const: аккумулятор получает константу из поля B."""
    machine.accumulator = instruction.operand


def execute_read(machine: Machine, instruction: Instruction) -> None:
    """read: аккумулятор получает значение ячейки с адресом B."""
    address = machine.check_address(instruction.operand)
    machine.accumulator = machine.data[address]


def execute_write(machine: Machine, instruction: Instruction) -> None:
    """write: ячейка с адресом B получает значение аккумулятора."""
    address = machine.check_address(instruction.operand)
    machine.data[address] = machine.accumulator


def execute_neg(machine: Machine, instruction: Instruction) -> None:
    """neg: аккумулятор получает минус значение ячейки (аккумулятор + B).

    Адрес операнда это сумма текущего значения аккумулятора и смещения B.
    """
    address = machine.check_address(machine.accumulator + instruction.operand)
    machine.accumulator = -machine.data[address]


HANDLERS: dict[int, Callable[[Machine, Instruction], None]] = {
    LOAD_CONST.opcode: execute_load_const,
    READ.opcode: execute_read,
    WRITE.opcode: execute_write,
    NEG.opcode: execute_neg,
}


def build_dump(machine: Machine, first: int, last: int) -> dict:
    """Собирает дамп ячеек памяти данных от first до last включительно."""
    return {
        "range": {"first": first, "last": last},
        "memory": {
            str(address): machine.data[address]
            for address in range(first, last + 1)
        },
    }


def check_range(first: int, last: int) -> Optional[str]:
    """Проверяет диапазон адресов дампа, возвращает текст ошибки или None."""
    top = DATA_MEMORY_SIZE - 1
    if not MIN_ADDRESS <= first <= last <= top:
        return (
            f"диапазон {first}..{last} неверен: нужны адреса от "
            f"{MIN_ADDRESS} до {top}, первый не больше последнего"
        )
    return None


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    """Разбирает параметры командной строки.

    При неверных параметрах argparse печатает подсказку и завершает
    программу с кодом 2.
    """
    parser = argparse.ArgumentParser(
        prog="vm",
        description="Интерпретатор учебной виртуальной машины (УВМ).",
        allow_abbrev=False,
    )
    parser.add_argument("program", help="двоичный файл с программой")
    parser.add_argument("dump", help="JSON-файл для дампа памяти")
    parser.add_argument(
        "--range",
        nargs=2,
        type=int,
        required=True,
        metavar=("ПЕРВЫЙ", "ПОСЛЕДНИЙ"),
        help="диапазон адресов памяти данных для дампа, включительно",
    )
    args = parser.parse_args(argv)
    problem = check_range(*args.range)
    if problem:
        parser.error(problem)
    return args


def main(argv: Optional[list[str]] = None) -> int:
    """Точка входа: выполняет программу и сохраняет дамп памяти."""
    args = parse_args(argv)
    first, last = args.range
    try:
        machine = Machine(read_bytes(args.program))
        machine.run()
        dump = json.dumps(build_dump(machine, first, last), indent=2)
        write_text(args.dump, dump + "\n")
    except FileError as error:
        print(f"Ошибка файла: {error}", file=sys.stderr)
        return EXIT_FILE_ERROR
    except MachineError as error:
        print(f"Ошибка выполнения: {error}", file=sys.stderr)
        return EXIT_PROGRAM_ERROR
    print(f"Выполнено команд: {machine.executed}")
    print(f"Аккумулятор: {machine.accumulator}")
    print(f"Дамп памяти {first}..{last} сохранён: {args.dump}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
