"""Command-line interface of the assembler."""

import argparse
from pathlib import Path
import sys

from src.instruction import parse_program
from src.machine_code import encode_instruction, encode_program, format_bytes


def parse_args(argv=None):
    """Read source path, output path and testing mode from the CLI."""
    parser = argparse.ArgumentParser(description="UVM assembler, variant 11")
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--test-mode", action="store_true")
    return parser.parse_args(argv)


def print_bytes(program):
    """Print the machine code of each instruction on a separate line."""
    for instruction in program:
        print(format_bytes(encode_instruction(instruction)))


def main(argv=None):
    """Read, assemble and save a source program, reporting any errors."""
    args = parse_args(argv)
    try:
        if args.source.resolve() == args.output.resolve():
            raise ValueError("Source and output must be different files")
        source = args.source.read_text(encoding="utf-8-sig")
        program = parse_program(source)
        args.output.write_bytes(encode_program(program))
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"Assembled instructions: {len(program)}")
    if args.test_mode:
        print_bytes(program)
    return 0


if __name__ == "__main__":
    sys.exit(main())
