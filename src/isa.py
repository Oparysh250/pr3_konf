"""Спецификация набора команд УВМ (Вариант 14)."""

from dataclasses import dataclass
from typing import Dict, Tuple

OP_LOAD_CONST = 5
OP_READ_MEM = 6
OP_WRITE_MEM = 7
OP_NOT_EQUAL = 4

CMD_SIZES: Dict[int, int] = {
    OP_LOAD_CONST: 4,
    OP_READ_MEM: 2,
    OP_WRITE_MEM: 4,
    OP_NOT_EQUAL: 4,
}

CMD_NAMES: Dict[int, str] = {
    OP_LOAD_CONST: "LOAD_CONST",
    OP_READ_MEM: "READ_MEM",
    OP_WRITE_MEM: "WRITE_MEM",
    OP_NOT_EQUAL: "NOT_EQUAL",
}

OPCODE_MASK = 0x07
OPCODE_SHIFT = 3
MAX_B_29BIT = (1 << 29) - 1
MAX_B_8BIT = (1 << 8) - 1
SHORT_CMD_SIZE = 2
LONG_CMD_SIZE = 4


@dataclass(frozen=True)
class Instruction:
    """Промежуточное представление одной команды УВМ."""

    opcode: int
    operand: int

    def to_dict(self) -> Dict[str, int]:
        """Возвращает представление команды в виде словаря полей."""
        return {"A": self.opcode, "B": self.operand}

    def encode(self) -> bytes:
        """Кодирует команду в машинный код (little-endian)."""
        validate_instruction(self.opcode, self.operand)
        size = CMD_SIZES[self.opcode]
        raw_val = (self.operand << OPCODE_SHIFT) | self.opcode
        return raw_val.to_bytes(size, byteorder="little")


def validate_instruction(opcode: int, operand: int) -> None:
    """Проверяет допустимость кода операции и диапазона операнда."""
    if opcode not in CMD_SIZES:
        raise ValueError(f"Неизвестный код операции A={opcode}")
    if operand < 0:
        raise ValueError(f"Отрицательный операнд B={operand}")
    max_val = MAX_B_8BIT if opcode == OP_READ_MEM else MAX_B_29BIT
    if operand > max_val:
        raise ValueError(f"Операнд B={operand} превышает предел {max_val}")


def decode_instruction(memory: bytearray, pc: int) -> Tuple[Instruction, int]:
    """Декодирует команду из памяти по указателю pc и возвращает новый pc."""
    if pc >= len(memory):
        raise IndexError("Выход за пределы памяти команд")
    opcode = memory[pc] & OPCODE_MASK
    if opcode not in CMD_SIZES:
        raise ValueError(f"Некорректный опкод {opcode} по адресу {pc}")
    size = CMD_SIZES[opcode]
    if pc + size > len(memory):
        raise ValueError("Неполная команда в конце бинарного файла")
    raw_bytes = memory[pc : pc + size]
    raw_val = int.from_bytes(raw_bytes, byteorder="little")
    operand = raw_val >> OPCODE_SHIFT
    return Instruction(opcode=opcode, operand=operand), pc + size
