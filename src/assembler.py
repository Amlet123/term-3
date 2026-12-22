"""Ассемблер УВМ: программа на языке YAML во внутреннее представление."""

from typing import Any

import yaml

from isa import BY_MNEMONIC, Instruction

MIN_OPERAND = 0
SINGLE_KEY = 1


class AssemblerError(Exception):
    """Ошибка в тексте программы со списком всех найденных проблем."""

    def __init__(self, problems: list[str]) -> None:
        """Запоминает список проблем и собирает из них текст ошибки."""
        super().__init__("; ".join(problems))
        self.problems = problems


def parse_item(item: Any) -> Instruction:
    """Разбирает один элемент списка вида {мнемоника: операнд}."""
    if not isinstance(item, dict) or len(item) != SINGLE_KEY:
        raise ValueError("ожидалась запись вида 'команда: число'")
    ((mnemonic, operand),) = item.items()
    spec = BY_MNEMONIC.get(mnemonic)
    if spec is None:
        known = ", ".join(BY_MNEMONIC)
        raise ValueError(
            f"неизвестная команда '{mnemonic}', нужна одна из: {known}"
        )
    if isinstance(operand, bool) or not isinstance(operand, int):
        raise ValueError(f"операнд команды {mnemonic} должен быть целым числом")
    if not MIN_OPERAND <= operand <= spec.operand_max:
        raise ValueError(
            f"операнд {operand} команды {mnemonic} вне диапазона "
            f"{MIN_OPERAND}..{spec.operand_max}"
        )
    return Instruction(spec.opcode, operand)


def load_document(text: str) -> list:
    """Читает YAML и проверяет, что программа это непустой список."""
    try:
        document = yaml.safe_load(text)
    except yaml.YAMLError as error:
        message = " ".join(str(error).split())
        raise AssemblerError([f"некорректный YAML: {message}"]) from error
    if not isinstance(document, list) or not document:
        raise AssemblerError(["программа должна быть непустым списком команд"])
    return document


def parse_program(text: str) -> list[Instruction]:
    """Переводит текст программы на YAML во внутреннее представление."""
    instructions: list[Instruction] = []
    problems: list[str] = []
    for number, item in enumerate(load_document(text), start=1):
        try:
            instructions.append(parse_item(item))
        except ValueError as error:
            problems.append(f"команда {number}: {error}")
    if problems:
        raise AssemblerError(problems)
    return instructions
