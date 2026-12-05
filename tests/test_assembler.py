"""Tests for the assembler command-line interface."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.assembler import main, parse_args

EXPECTED = bytes.fromhex("87 1B 00 92 01 DB 13 00 61 21 00")
SOURCE = "examples/specification.asm"


class TestAssembler(unittest.TestCase):
    """Verify stage-two CLI behavior and binary output."""

    def test_arguments(self):
        """Read all three required configuration options."""
        args = parse_args(["--source", "a.asm", "--output", "a.bin",
                           "--test-mode"])
        self.assertEqual(args.source, Path("a.asm"))
        self.assertEqual(args.output, Path("a.bin"))
        self.assertTrue(args.test_mode)

    def test_specification_output(self):
        """Print the command count and exact bytes, and save the binary."""
        with TemporaryDirectory() as folder, redirect_stdout(
            StringIO()
        ) as out:
            output = Path(folder) / "program.bin"
            result = main(["--source", SOURCE, "--output", str(output),
                           "--test-mode"])
            self.assertEqual(output.read_bytes(), EXPECTED)
        self.assertEqual(result, 0)
        self.assertEqual(out.getvalue().splitlines(), [
            "Assembled instructions: 4", "0x87, 0x1B, 0x00",
            "0x92, 0x01", "0xDB, 0x13, 0x00", "0x61, 0x21, 0x00",
        ])

    def test_no_test_mode(self):
        """Print only the count in ordinary mode, while saving the bytes."""
        with TemporaryDirectory() as folder, redirect_stdout(
            StringIO()
        ) as out:
            output = Path(folder) / "program.bin"
            result = main(["--source", SOURCE, "--output", str(output)])
            self.assertEqual(output.read_bytes(), EXPECTED)
        self.assertEqual(result, 0)
        self.assertEqual(out.getvalue(), "Assembled instructions: 4\n")

    def test_missing_source(self):
        """Return an error when the source cannot be opened."""
        with TemporaryDirectory() as folder, redirect_stderr(
            StringIO()
        ) as out:
            source = Path(folder) / "missing.asm"
            output = Path(folder) / "a.bin"
            result = main(["--source", str(source), "--output", str(output)])
            self.assertFalse(output.exists())
        self.assertEqual(result, 1)
        self.assertIn("Error:", out.getvalue())

    def test_missing_argument(self):
        """Reject an incomplete CLI configuration."""
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            parse_args(["--source", "a.asm"])

    def test_same_file(self):
        """Protect the input from accidental overwrite."""
        with TemporaryDirectory() as folder, redirect_stderr(StringIO()):
            source = Path(folder) / "a.asm"
            source.write_text("LOAD 1", encoding="utf-8")
            result = main(["--source", str(source), "--output", str(source)])
            self.assertEqual(source.read_text(encoding="utf-8"), "LOAD 1")
        self.assertEqual(result, 1)

    def test_bad_source(self):
        """Reject invalid input without creating a binary file."""
        with TemporaryDirectory() as folder, redirect_stderr(StringIO()):
            source = Path(folder) / "a.asm"
            source.write_text("UNKNOWN 5", encoding="utf-8")
            output = Path(folder) / "a.bin"
            result = main(["--source", str(source), "--output", str(output)])
            self.assertFalse(output.exists())
        self.assertEqual(result, 1)
