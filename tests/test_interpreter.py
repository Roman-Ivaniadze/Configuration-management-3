"""Tests for unified memory, decoding and instruction execution."""

from contextlib import redirect_stderr, redirect_stdout
import csv
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.instruction import Instruction, parse_program
from src.interpreter import (
    execute_instruction, execute_program, main, save_dump, validate_range,
)
from src.machine_code import decode_instruction, encode_program
from src.memory import MEMORY_SIZE, create_memory, read_value, write_value


class InterpreterTests(unittest.TestCase):
    """Check the virtual machine and its CLI."""

    def test_decode_specification(self):
        """Decode the four reference instructions with variable sizes."""
        code = bytes.fromhex("87 1B 00 92 01 DB 13 00 61 21 00")
        memory = create_memory(code)
        position = 0
        result = []
        for _ in range(4):
            instruction, position = decode_instruction(
                memory, position, len(code))
            result.append(instruction)
        self.assertEqual(result, [Instruction(7, 440), Instruction(2, 25),
                                  Instruction(11, 317), Instruction(1, 534)])
        self.assertEqual(position, len(code))

    def test_bad_code(self):
        """Reject unknown opcodes, truncated commands and invalid padding."""
        for code in (b"\x00", b"\x07", b"\x07\x00\xf0"):
            with self.subTest(code=code), self.assertRaises(ValueError):
                execute_program(code)

    def test_unified_memory(self):
        """Read program bytes as data and store their value elsewhere."""
        code = encode_program(parse_program("LOAD 0\nREAD 0\nWRITE 100"))
        memory = execute_program(code)
        self.assertEqual(memory[:len(code)], list(code))
        self.assertEqual(memory[100], code[0])

    def test_modified_instruction(self):
        """Execute a command whose operand was changed through shared memory."""
        source = "LOAD 23\nWRITE 6\nLOAD 0\nWRITE 100"
        memory = execute_program(encode_program(parse_program(source)))
        self.assertEqual(memory[100], 1)

    def test_copy_array(self):
        """Copy three values using the example assembly program."""
        path = Path(__file__).resolve().parents[1] / "examples" / "copy.asm"
        code = encode_program(parse_program(path.read_text(encoding="utf-8")))
        memory = execute_program(code)
        self.assertEqual(memory[100:106], [10, 20, 30, 10, 20, 30])

    def test_memory_limits(self):
        """Reject invalid addresses and permit the last memory cell."""
        memory = create_memory(b"")
        write_value(memory, MEMORY_SIZE - 1, 42)
        self.assertEqual(read_value(memory, MEMORY_SIZE - 1), 42)
        for address in (-1, MEMORY_SIZE):
            with self.assertRaises(ValueError):
                read_value(memory, address)
            with self.assertRaises(ValueError):
                write_value(memory, address, 42)

    def test_oversized_program(self):
        """Reject a binary program too large for shared memory."""
        with self.assertRaises(ValueError):
            create_memory(bytes(MEMORY_SIZE + 1))

    def test_comparison(self):
        """Compare greater, equal and smaller values with a memory cell."""
        memory = create_memory(b"")
        write_value(memory, 100, 191)
        instruction = parse_program("GT 100")[0]
        for value, expected in ((200, 1), (191, 0), (100, 0)):
            with self.subTest(value=value):
                result = execute_instruction(instruction, memory, value)
                self.assertEqual(result, expected)
        self.assertEqual(read_value(memory, 100), 191)

    def test_comparison_example(self):
        """Execute the comparison example and check stored results."""
        path = Path(__file__).resolve().parents[1] / "examples" / "compare.asm"
        code = encode_program(parse_program(path.read_text(encoding="utf-8")))
        memory = execute_program(code)
        self.assertEqual(memory[100:104], [191, 1, 0, 0])

    def test_comparison_address(self):
        """Use the last address directly, not as an accumulator offset."""
        source = f"LOAD 4\nWRITE {MEMORY_SIZE - 1}\nLOAD 5\n"
        source += f"GT {MEMORY_SIZE - 1}\nWRITE 100"
        memory = execute_program(encode_program(parse_program(source)))
        self.assertEqual(memory[100], 1)

    def test_unsupported_operation(self):
        """Reject unknown operation codes in the execution function."""
        memory = create_memory(b"")
        with self.assertRaises(ValueError):
            execute_instruction(Instruction(0, 0), memory, 0)

    def test_invalid_range(self):
        """Reject reversed or out-of-bounds memory dump ranges."""
        for start, end in ((2, 1), (-1, 1), (0, MEMORY_SIZE)):
            with self.assertRaises(ValueError):
                validate_range(start, end)

    def test_csv(self):
        """Save a CSV header and all requested addresses inclusively."""
        with TemporaryDirectory() as directory:
            path = Path(directory) / "dump.csv"
            memory = create_memory(b"")
            write_value(memory, 100, 42)
            save_dump(memory, path, 100, 101)
            with path.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.reader(stream))
        self.assertEqual(rows, [["address", "value"], ["100", "42"],
                                ["101", "0"]])

    def test_cli(self):
        """Execute a binary file through the CLI and verify its CSV dump."""
        with TemporaryDirectory() as directory:
            source = Path(directory) / "program.bin"
            output = Path(directory) / "dump.csv"
            source.write_bytes(encode_program(parse_program(
                "LOAD 42\nWRITE 100")))
            args = ["--input", str(source), "--output", str(output),
                    "--range", "100", "100"]
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main(args), 0)
            self.assertEqual(output.read_text(), "address,value\n100,42\n")

    def test_cli_same_path(self):
        """Protect the binary input from being overwritten by a CSV dump."""
        with TemporaryDirectory() as directory:
            source = Path(directory) / "program.bin"
            source.write_bytes(b"\x07\x00\x00")
            args = ["--input", str(source), "--output", str(source),
                    "--range", "0", "1"]
            with redirect_stderr(io.StringIO()):
                self.assertEqual(main(args), 1)
            self.assertEqual(source.read_bytes(), b"\x07\x00\x00")
