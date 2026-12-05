"""Tests for the assembler command-line interface."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.assembler import main, parse_args


class TestAssembler(unittest.TestCase):
    """Verify stage-one CLI behavior."""

    def test_arguments(self):
        """Read all three required configuration options."""
        args = parse_args(["--source", "a.asm", "--output", "a.bin",
                           "--test-mode"])
        self.assertEqual(args.source, Path("a.asm"))
        self.assertEqual(args.output, Path("a.bin"))
        self.assertTrue(args.test_mode)

    def test_specification_output(self):
        """Print exact field pairs without creating a binary at stage one."""
        with TemporaryDirectory() as folder, redirect_stdout(
            StringIO()
        ) as out:
            output = Path(folder) / "program.bin"
            result = main(["--source", "examples/specification.asm",
                           "--output", str(output), "--test-mode"])
            self.assertFalse(output.exists())
        self.assertEqual(result, 0)
        self.assertEqual(out.getvalue().splitlines(), [
            "A=7, B=440", "A=2, B=25", "A=11, B=317", "A=1, B=534",
        ])

    def test_no_test_mode(self):
        """Do not print intermediate fields in ordinary mode."""
        with redirect_stdout(StringIO()) as out:
            result = main(["--source", "examples/specification.asm",
                           "--output", "program.bin"])
        self.assertEqual(result, 0)
        self.assertEqual(out.getvalue(), "")

    def test_missing_source(self):
        """Return an error when the source cannot be opened."""
        with TemporaryDirectory() as folder, redirect_stderr(
            StringIO()
        ) as out:
            source = Path(folder) / "missing.asm"
            result = main(["--source", str(source), "--output", "a.bin"])
        self.assertEqual(result, 1)
        self.assertIn("Error:", out.getvalue())

    def test_missing_argument(self):
        """Reject an incomplete CLI configuration."""
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            parse_args(["--source", "a.asm"])
