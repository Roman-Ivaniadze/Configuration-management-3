"""Command-line interface of the assembler."""

import argparse
from pathlib import Path
import sys

from src.instruction import parse_program


def parse_args(argv=None):
    """Read source path, output path and testing mode from the CLI."""
    parser = argparse.ArgumentParser(description="UVM assembler, variant 11")
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--test-mode", action="store_true")
    return parser.parse_args(argv)


def print_fields(program):
    """Print intermediate fields in specification order."""
    for instruction in program:
        print(f"A={instruction.a}, B={instruction.b}")


def main(argv=None):
    """Read the source and perform the stage-one translation."""
    args = parse_args(argv)
    try:
        source = args.source.read_text(encoding="utf-8-sig")
        program = parse_program(source)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    if args.test_mode:
        print_fields(program)
    return 0


if __name__ == "__main__":
    sys.exit(main())
