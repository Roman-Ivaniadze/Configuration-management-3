"""Tests for the binary encoding of the variant-11 instruction set."""

import unittest

from src.instruction import Instruction, parse_program
from src.machine_code import encode_instruction, encode_program, format_bytes


class TestMachineCode(unittest.TestCase):
    """Check exact encoding, field boundaries and invalid instructions."""

    def test_specification(self):
        """Match every byte sequence specified in the assignment."""
        cases = [(7, 440, "87 1B 00"), (2, 25, "92 01"),
                 (11, 317, "DB 13 00"), (1, 534, "61 21 00")]
        for a, b, expected in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(encode_instruction(Instruction(a, b)),
                                 bytes.fromhex(expected))

    def test_maximum_operands(self):
        """Keep the highest operand bits and zero the unused bits."""
        cases = [(7, 65535, "F7 FF 0F"), (2, 511, "F2 1F"),
                 (11, 131071, "FB FF 1F"), (1, 131071, "F1 FF 1F")]
        for a, b, expected in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(encode_instruction(Instruction(a, b)),
                                 bytes.fromhex(expected))

    def test_zero_operands(self):
        """Encode zero operands with the correct command sizes."""
        program = parse_program("LOAD 0\nREAD 0\nWRITE 0\nGT 0")
        self.assertEqual(encode_program(program),
                         bytes.fromhex("07 00 00 02 00 0B 00 00 01 00 00"))

    def test_program(self):
        """Concatenate commands in source order without extra bytes."""
        program = parse_program("LOAD 440\nREAD 25\nWRITE 317\nGT 534")
        self.assertEqual(encode_program(program),
                         bytes.fromhex("87 1B 00 92 01 DB 13 00 61 21 00"))

    def test_invalid_fields(self):
        """Reject invalid intermediate values even without the text parser."""
        cases = [(0, 0), (7, -1), (7, 65536), (2, 512),
                 (11, 131072), (1, 131072)]
        for a, b in cases:
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                encode_instruction(Instruction(a, b))

    def test_format_bytes(self):
        """Use the hexadecimal display convention of the assignment."""
        self.assertEqual(format_bytes(bytes.fromhex("87 1B 00")),
                         "0x87, 0x1B, 0x00")

    def test_empty_program(self):
        """Produce an empty byte sequence for an empty instruction list."""
        self.assertEqual(encode_program([]), b"")
