"""Ассемблер УВМ, командная строка."""

import argparse
import sys
from typing import Optional

from assembler import AssemblerError, parse_program
from files import FileError, read_text, write_bytes
from machine_code import EncodeError, encode, format_bytes

EXIT_OK = 0
EXIT_SOURCE_ERROR = 1
EXIT_FILE_ERROR = 3


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    """Разбирает параметры командной строки.

    При неверных параметрах argparse печатает подсказку и завершает
    программу с кодом 2.
    """
    parser = argparse.ArgumentParser(
        prog="asm",
        description="Ассемблер учебной виртуальной машины (УВМ).",
        allow_abbrev=False,
    )
    parser.add_argument("source", help="исходный файл с программой на YAML")
    parser.add_argument("output", help="двоичный файл-результат")
    parser.add_argument(
        "--test",
        action="store_true",
        help="режим тестирования: вывести байты каждой команды",
    )
    return parser.parse_args(argv)


def report_problems(path: str, error: Exception) -> None:
    """Печатает проблемы исходного файла в stderr."""
    problems = getattr(error, "problems", [str(error)])
    print(f"Ошибка в программе ({path}):", file=sys.stderr)
    for problem in problems:
        print(f"  - {problem}", file=sys.stderr)


def main(argv: Optional[list[str]] = None) -> int:
    """Точка входа: переводит программу в машинный код и пишет файл."""
    args = parse_args(argv)
    try:
        instructions = parse_program(read_text(args.source))
        chunks = [encode(instruction) for instruction in instructions]
        binary = b"".join(chunks)
        write_bytes(args.output, binary)
    except FileError as error:
        print(f"Ошибка файла: {error}", file=sys.stderr)
        return EXIT_FILE_ERROR
    except (AssemblerError, EncodeError) as error:
        report_problems(args.source, error)
        return EXIT_SOURCE_ERROR
    if args.test:
        for chunk in chunks:
            print(format_bytes(chunk))
    print(f"Размер двоичного файла: {len(binary)} байт")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
