"""Модульные и интеграционные тесты ассемблера и интерпретатора УВМ."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from assembler import assemble_to_bytes, main as asm_main, parse_program
from interpreter import VirtualMachine, main as interp_main
from isa import (
    OP_LOAD_CONST,
    OP_NOT_EQUAL,
    OP_READ_MEM,
    OP_WRITE_MEM,
    Instruction,
)


class TestAssemblerSpecification(unittest.TestCase):
    """Тесты соответствия двоичного кодирования спецификации Варианта 14."""

    def test_load_const_encoding(self) -> None:
        """Проверка теста A=5, B=873 -> 0x4D, 0x1B, 0x00, 0x00."""
        instr = Instruction(OP_LOAD_CONST, 873)
        self.assertEqual(instr.encode(), bytes([0x4D, 0x1B, 0x00, 0x00]))

    def test_read_mem_encoding(self) -> None:
        """Проверка теста A=6, B=188 -> 0xE6, 0x05."""
        instr = Instruction(OP_READ_MEM, 188)
        self.assertEqual(instr.encode(), bytes([0xE6, 0x05]))

    def test_write_mem_encoding(self) -> None:
        """Проверка теста A=7, B=131 -> 0x1F, 0x04, 0x00, 0x00."""
        instr = Instruction(OP_WRITE_MEM, 131)
        self.assertEqual(instr.encode(), bytes([0x1F, 0x04, 0x00, 0x00]))

    def test_not_equal_encoding(self) -> None:
        """Проверка теста A=4, B=587 -> 0x5C, 0x12, 0x00, 0x00."""
        instr = Instruction(OP_NOT_EQUAL, 587)
        self.assertEqual(instr.encode(), bytes([0x5C, 0x12, 0x00, 0x00]))

    def test_parse_algebraic_syntax(self) -> None:
        """Проверка разбора текстового представления в промежуточное."""
        source = """
        acc = 873
        acc = mem[acc + 188]
        mem[131] = acc
        mem[587] != acc
        """
        program = parse_program(source)
        expected = [
            Instruction(OP_LOAD_CONST, 873),
            Instruction(OP_READ_MEM, 188),
            Instruction(OP_WRITE_MEM, 131),
            Instruction(OP_NOT_EQUAL, 587),
        ]
        self.assertEqual(program, expected)


class TestInterpreterExecution(unittest.TestCase):
    """Тесты выполнения программ в интерпретаторе УВМ."""

    def test_array_copy(self) -> None:
        """Проверка программы копирования массива (Этап 3)."""
        root = Path(__file__).resolve().parent.parent
        src_path = root / "examples/copy_array.uvm"
        code = assemble_to_bytes(parse_program(src_path.read_text("utf-8")))
        vm = VirtualMachine()
        vm.load_program(code)
        vm.run()
        self.assertEqual(vm.data_memory[20:24], [100, 200, 300, 400])

    def test_vector_not_equal_task(self) -> None:
        """Проверка основной задачи: вектор длины 7 != 9 (Этап 5)."""
        root = Path(__file__).resolve().parent.parent
        src_path = root / "examples/task_vector.uvm"
        with tempfile.TemporaryDirectory() as tmp_dir:
            bin_file = Path(tmp_dir) / "prog.bin"
            dump_file = Path(tmp_dir) / "dump.json"
            asm_main([str(src_path), str(bin_file)])
            interp_main([str(bin_file), str(dump_file), "0", "16"])
            dump = json.loads(dump_file.read_text("utf-8"))

        expected_src = [9, 15, 9, 0, 9, 42, 7]
        expected_dst = [0, 1, 0, 1, 0, 1, 1]
        for idx, val in enumerate(expected_src):
            self.assertEqual(dump[str(idx)], val)
        for idx, val in enumerate(expected_dst):
            self.assertEqual(dump[str(10 + idx)], val)


if __name__ == "__main__":
    unittest.main()
