"""Tests of the assembly syntax and intermediate representation."""

import unittest
from pathlib import Path

from src.instruction import Instruction, parse_program


class TestInstruction(unittest.TestCase):
    """Verify the variant-11 command set and validation."""

    def test_specification(self):
        """Verify all four field pairs from the specification."""
        source = Path("examples/specification.asm").read_text(encoding="utf-8")
        self.assertEqual(parse_program(source), [
            Instruction(7, 440), Instruction(2, 25),
            Instruction(11, 317), Instruction(1, 534),
        ])

    def test_spacing(self):
        """Accept empty lines, whitespace and lowercase mnemonics."""
        self.assertEqual(parse_program("\n  load\t 5\n\n"), [Instruction(7, 5)])

    def test_field_limits(self):
        """Accept the largest operand of each instruction."""
        source = "LOAD 65535\nREAD 511\nWRITE 131071\nGT 131071"
        self.assertEqual(parse_program(source), [
            Instruction(7, 65535), Instruction(2, 511),
            Instruction(11, 131071), Instruction(1, 131071),
        ])

    def test_overflow(self):
        """Reject operands wider than their specification fields."""
        for source in ("LOAD 65536", "READ 512", "WRITE 131072", "GT 131072"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_program(source)

    def test_bad_operand(self):
        """Reject negative and nondecimal operands."""
        for source in ("LOAD -1", "READ x", "GT 1.5", "WRITE 0x10"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_program(source)

    def test_bad_mnemonic(self):
        """Reject unknown instructions."""
        with self.assertRaisesRegex(ValueError, "unknown mnemonic"):
            parse_program("ADD 1")

    def test_wrong_token_count(self):
        """Reject missing or excessive operands."""
        for source in ("LOAD", "GT 1 2"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_program(source)

    def test_line_number(self):
        """Report the original source line of a syntax error."""
        with self.assertRaisesRegex(ValueError, "Line 3"):
            parse_program("LOAD 0\n\nUNKNOWN 5")
