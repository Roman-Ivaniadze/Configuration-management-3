"""End-to-end tests for the three vector comparison programs."""

from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.assembler import main as assemble
from src.interpreter import main as interpret

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class VectorTests(unittest.TestCase):
    """Verify the original vector, threshold and separate result vector."""

    def check_vector(self, name, values, expected):
        """Assemble, execute and inspect the CSV for one input vector."""
        with TemporaryDirectory() as directory:
            binary = Path(directory) / "vector.bin"
            dump = Path(directory) / "vector.csv"
            source = EXAMPLES / name
            with redirect_stdout(io.StringIO()):
                self.assertEqual(assemble([
                    "--source", str(source), "--output", str(binary),
                ]), 0)
                self.assertEqual(interpret([
                    "--input", str(binary), "--output", str(dump),
                    "--range", "100", "110",
                ]), 0)
            with dump.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.reader(stream))
        self.assertEqual(rows[0], ["address", "value"])
        self.assertEqual([int(row[0]) for row in rows[1:]],
                         list(range(100, 111)))
        self.assertEqual([int(row[1]) for row in rows[1:]],
                         [191] + values + expected)

    def test_mixed_vector(self):
        """Check values below, equal to and above the threshold."""
        self.check_vector("vector1.asm", [100, 191, 192, 250, 0],
                          [0, 0, 1, 1, 0])

    def test_greater_vector(self):
        """Check a vector where every comparison is true."""
        self.check_vector("vector2.asm", [192, 200, 300, 400, 500],
                          [1, 1, 1, 1, 1])

    def test_not_greater_vector(self):
        """Check a vector where every comparison is false."""
        self.check_vector("vector3.asm", [0, 10, 100, 190, 191],
                          [0, 0, 0, 0, 0])
