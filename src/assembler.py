"""CLI-ассемблер для УВМ с алгебраическим синтаксисом (Вариант 14)."""

import argparse
import re
import sys
from pathlib import Path
from typing import List

from isa import (
    OP_LOAD_CONST,
    OP_NOT_EQUAL,
    OP_READ_MEM,
    OP_WRITE_MEM,
    Instruction,
)

PATTERN_LOAD = re.compile(r"^acc\s*=\s*(\d+)$")
PATTERN_READ = re.compile(r"^acc\s*=\s*mem\[\s*acc\s*\+\s*(\d+)\s*\]$")
PATTERN_WRITE = re.compile(r"^mem\[\s*(\d+)\s*\]\s*=\s*acc$")
PATTERN_NEQ = re.compile(r"^mem\[\s*(\d+)\s*\]\s*!=\s*acc$")


def strip_comment(line: str) -> str:
    """Удаляет однострочные комментарии (# или //) и крайние пробелы."""
    for marker in ("#", "//"):
        if marker in line:
            line = line.split(marker, 1)[0]
    return line.strip()


def parse_line(line: str, line_num: int) -> Instruction:
    """Разбирает одну строку программы на алгебраическом языке УВМ."""
    match_load = PATTERN_LOAD.match(line)
    if match_load:
        return Instruction(OP_LOAD_CONST, int(match_load.group(1)))

    match_read = PATTERN_READ.match(line)
    if match_read:
        return Instruction(OP_READ_MEM, int(match_read.group(1)))

    match_write = PATTERN_WRITE.match(line)
    if match_write:
        return Instruction(OP_WRITE_MEM, int(match_write.group(1)))

    match_neq = PATTERN_NEQ.match(line)
    if match_neq:
        return Instruction(OP_NOT_EQUAL, int(match_neq.group(1)))

    raise SyntaxError(f"Синтаксическая ошибка в строке {line_num}: '{line}'")


def parse_program(source: str) -> List[Instruction]:
    """Транслирует исходный текст программы в список команд."""
    instructions: List[Instruction] = []
    for idx, raw_line in enumerate(source.splitlines(), start=1):
        clean_line = strip_comment(raw_line)
        if clean_line:
            instructions.append(parse_line(clean_line, idx))
    return instructions


def assemble_to_bytes(instructions: List[Instruction]) -> bytes:
    """Формирует машинный код из промежуточного представления."""
    buffer = bytearray()
    for instr in instructions:
        buffer.extend(instr.encode())
    return bytes(buffer)


def format_bytes_hex(data: bytes) -> str:
    """Форматирует последовательность байтов в строку вида 0x4D, 0x1B..."""
    return ", ".join(f"0x{b:02X}" for b in data)


def print_test_output(instructions: List[Instruction]) -> None:
    """Выводит промежуточное и байтовое представление в режиме теста."""
    for instr in instructions:
        fields = f"(A={instr.opcode}, B={instr.operand})"
        hex_str = format_bytes_hex(instr.encode())
        print(f"{fields} -> {hex_str}")


def build_arg_parser() -> argparse.ArgumentParser:
    """Создает парсер аргументов командной строки ассемблера."""
    parser = argparse.ArgumentParser(
        description="Ассемблер УВМ (Вариант 14, алгебраический синтаксис)."
    )
    parser.add_argument("source", help="Путь к исходному файлу программы")
    parser.add_argument("output", help="Путь к выходному двоичному файлу")
    parser.add_argument(
        "-t",
        "--test",
        action="store_true",
        help="Включить режим тестирования",
    )
    return parser


def main(argv: List[str] | None = None) -> int:
    """Точка входа CLI-приложения ассемблера."""
    args = build_arg_parser().parse_args(argv)
    source_text = Path(args.source).read_text(encoding="utf-8")
    instructions = parse_program(source_text)
    binary_data = assemble_to_bytes(instructions)
    Path(args.output).write_bytes(binary_data)

    print(f"Ассемблировано команд: {len(instructions)}")
    if args.test:
        print_test_output(instructions)
    return 0


if __name__ == "__main__":
    sys.exit(main())
