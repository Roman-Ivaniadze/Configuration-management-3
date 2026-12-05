"""Command-line interpreter for the educational virtual machine."""

import argparse
import csv
from pathlib import Path
import sys

from src.instruction import OPCODES
from src.machine_code import decode_instruction
from src.memory import (
    EMPTY_VALUE, check_address, create_memory, read_value, write_value,
)


def execute_instruction(instruction, memory, accumulator):
    """Execute a command and return the updated accumulator."""
    opcode, operand = instruction.a, instruction.b
    if opcode == OPCODES["LOAD"]:
        return operand
    if opcode == OPCODES["READ"]:
        return read_value(memory, accumulator + operand)
    if opcode == OPCODES["WRITE"]:
        write_value(memory, operand, accumulator)
        return accumulator
    if opcode == OPCODES["GT"]:
        return int(accumulator > read_value(memory, operand))
    raise ValueError(f"Unsupported opcode: {opcode}")


def execute_program(code):
    """Decode and execute commands sequentially in unified memory."""
    memory = create_memory(code)
    position = EMPTY_VALUE
    accumulator = EMPTY_VALUE
    while position < len(code):
        instruction, position = decode_instruction(memory, position, len(code))
        accumulator = execute_instruction(instruction, memory, accumulator)
    return memory


def validate_range(start, end):
    """Check the inclusive address interval for a memory dump."""
    check_address(start)
    check_address(end)
    if start > end:
        raise ValueError("Start address must not exceed end address")


def save_dump(memory, path, start, end):
    """Write the requested inclusive memory range to a CSV file."""
    validate_range(start, end)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("address", "value"))
        for address in range(start, end + 1):
            writer.writerow((address, read_value(memory, address)))


def parse_args(argv=None):
    """Read binary path, CSV output path and memory address range."""
    parser = argparse.ArgumentParser(description="UVM interpreter, variant 11")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--range", required=True, nargs=2, type=int,
                        metavar=("START", "END"))
    return parser.parse_args(argv)


def main(argv=None):
    """Execute a binary program and save its memory dump."""
    args = parse_args(argv)
    try:
        if args.input.resolve() == args.output.resolve():
            raise ValueError("Input and output must be different files")
        start, end = args.range
        validate_range(start, end)
        memory = execute_program(args.input.read_bytes())
        save_dump(memory, args.output, start, end)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print("Memory dump saved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
