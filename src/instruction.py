"""Instruction set and intermediate representation of the virtual machine."""

from dataclasses import dataclass

OPCODES = {"LOAD": 7, "READ": 2, "WRITE": 11, "GT": 1}
OPERAND_BITS = {"LOAD": 16, "READ": 9, "WRITE": 17, "GT": 17}
MIN_OPERAND = 0
TOKEN_COUNT = 2


@dataclass(frozen=True)
class Instruction:
    """Store the opcode field A and operand field B."""

    a: int
    b: int


def parse_operand(token, mnemonic, line_number):
    """Parse an unsigned decimal operand and check its field width."""
    if not token.isascii() or not token.isdecimal():
        raise ValueError(f"Line {line_number}: expected unsigned decimal")
    value = int(token)
    limit = (1 << OPERAND_BITS[mnemonic]) - 1
    if not MIN_OPERAND <= value <= limit:
        raise ValueError(f"Line {line_number}: operand exceeds {limit}")
    return value


def parse_instruction(line, line_number):
    """Translate one assembly line into the intermediate representation."""
    tokens = line.split()
    if len(tokens) != TOKEN_COUNT:
        raise ValueError(f"Line {line_number}: expected mnemonic and operand")
    mnemonic, token = tokens
    mnemonic = mnemonic.upper()
    if mnemonic not in OPCODES:
        raise ValueError(f"Line {line_number}: unknown mnemonic {mnemonic}")
    operand = parse_operand(token, mnemonic, line_number)
    return Instruction(OPCODES[mnemonic], operand)


def parse_program(source):
    """Translate nonempty source lines into a list of instructions."""
    return [
        parse_instruction(line, number)
        for number, line in enumerate(source.splitlines(), start=1)
        if line.strip()
    ]
