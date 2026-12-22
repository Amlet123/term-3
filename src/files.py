"""Чтение и запись файлов с понятными сообщениями об ошибках."""

SOURCE_ENCODING = "utf-8-sig"


class FileError(Exception):
    """Файл не удалось прочитать или записать."""


def write_bytes(path: str, data: bytes) -> None:
    """Записывает двоичный файл, перезаписывая существующий."""
    try:
        with open(path, "wb") as handle:
            handle.write(data)
    except OSError as error:
        reason = error.strerror or error
        raise FileError(f"не удалось записать '{path}': {reason}") from error


def read_bytes(path: str) -> bytes:
    """Читает двоичный файл целиком."""
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as error:
        reason = error.strerror or error
        raise FileError(f"не удалось прочитать '{path}': {reason}") from error


def write_text(path: str, text: str) -> None:
    """Записывает текстовый файл в UTF-8, перезаписывая существующий."""
    try:
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    except OSError as error:
        reason = error.strerror or error
        raise FileError(f"не удалось записать '{path}': {reason}") from error


def read_text(path: str) -> str:
    """Читает текстовый файл в UTF-8 (BOM допускается)."""
    try:
        with open(path, encoding=SOURCE_ENCODING) as handle:
            return handle.read()
    except UnicodeDecodeError as error:
        raise FileError(f"'{path}' не в кодировке UTF-8") from error
    except OSError as error:
        reason = error.strerror or error
        raise FileError(f"не удалось прочитать '{path}': {reason}") from error
