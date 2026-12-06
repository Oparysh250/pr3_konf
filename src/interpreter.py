"""CLI-интерпретатор для учебной виртуальной машины (Вариант 14)."""

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List

from isa import (
    OP_LOAD_CONST,
    OP_NOT_EQUAL,
    OP_READ_MEM,
    OP_WRITE_MEM,
    Instruction,
    decode_instruction,
)

DEFAULT_DATA_MEM_SIZE = 4096


class VirtualMachine:
    """Интерпретатор УВМ с раздельной памятью команд и данных."""

    def __init__(self, data_size: int = DEFAULT_DATA_MEM_SIZE) -> None:
        """Инициализирует регистр-аккумулятор и память данных."""
        self.acc: int = 0
        self.data_memory: List[int] = [0] * data_size
        self.code_memory: bytearray = bytearray()

    def load_program(self, binary_code: bytes) -> None:
        """Загружает бинарный код программы в память команд."""
        self.code_memory = bytearray(binary_code)

    def _check_data_addr(self, addr: int) -> None:
        """Проверяет корректность адреса в памяти данных."""
        if addr < 0 or addr >= len(self.data_memory):
            raise IndexError(f"Адрес памяти данных вне диапазона: {addr}")

    def execute_instruction(self, instr: Instruction) -> None:
        """Выполняет одну декодированную команду УВМ."""
        if instr.opcode == OP_LOAD_CONST:
            self.acc = instr.operand
        elif instr.opcode == OP_READ_MEM:
            addr = self.acc + instr.operand
            self._check_data_addr(addr)
            self.acc = self.data_memory[addr]
        elif instr.opcode == OP_WRITE_MEM:
            self._check_data_addr(instr.operand)
            self.data_memory[instr.operand] = self.acc
        elif instr.opcode == OP_NOT_EQUAL:
            self._check_data_addr(instr.operand)
            left = self.data_memory[instr.operand]
            self.data_memory[instr.operand] = int(left != self.acc)
        else:
            raise ValueError(f"Неподдерживаемый опкод: {instr.opcode}")

    def run(self) -> None:
        """Запускает основной цикл выборки, декодирования и выполнения."""
        pc = 0
        code_len = len(self.code_memory)
        while pc < code_len:
            instr, pc = decode_instruction(self.code_memory, pc)
            self.execute_instruction(instr)

    def dump_memory(self, start: int, end: int) -> Dict[str, int]:
        """Формирует срез памяти данных в диапазоне [start, end]."""
        if start < 0 or end >= len(self.data_memory) or start > end:
            raise ValueError(f"Некорректный диапазон адресов: {start}..{end}")
        return {
            str(addr): self.data_memory[addr] for addr in range(start, end + 1)
        }


def build_arg_parser() -> argparse.ArgumentParser:
    """Создает парсер аргументов командной строки интерпретатора."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ (Вариант 14)."
    )
    parser.add_argument("binary", help="Путь к бинарному файлу программы")
    parser.add_argument("dump", help="Путь к выходному JSON-файлу дампа")
    parser.add_argument("start", type=int, help="Начальный адрес дампа")
    parser.add_argument("end", type=int, help="Конечный адрес дампа (вкл.)")
    return parser


def main(argv: List[str] | None = None) -> int:
    """Точка входа CLI-приложения интерпретатора."""
    args = build_arg_parser().parse_args(argv)
    binary_data = Path(args.binary).read_bytes()

    vm = VirtualMachine()
    vm.load_program(binary_data)
    vm.run()

    dump_data = vm.dump_memory(args.start, args.end)
    json_text = json.dumps(dump_data, indent=2, ensure_ascii=False)
    Path(args.dump).write_text(f"{json_text}\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
