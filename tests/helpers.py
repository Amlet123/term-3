"""Общие вспомогательные средства для тестов."""

import os
import shutil
import tempfile
import unittest

from assembler import parse_program
from machine_code import encode


def assemble(text: str) -> bytes:
    """Переводит текст программы на YAML в машинный код."""
    return b"".join(encode(item) for item in parse_program(text))


class TempDirTestCase(unittest.TestCase):
    """Основа для тестов, которым нужны временные файлы."""

    def make_folder(self) -> str:
        """Создаёт временную папку, удаляемую после теста."""
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, True)
        return folder

    def write_file(self, text, name="program.yaml", encoding="utf-8") -> str:
        """Записывает файл во временную папку и возвращает его путь."""
        path = os.path.join(self.make_folder(), name)
        with open(path, "w", encoding=encoding, newline="") as handle:
            handle.write(text)
        return path
