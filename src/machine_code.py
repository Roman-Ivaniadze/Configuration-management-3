"""Encode intermediate instructions according to the UVM bit layout."""

from src.instruction import MIN_OPERAND, OPCODES, OPERAND_BITS

OPCODE_BITS = 4
BYTE_ORDER = "little"
COMMAND_SIZES = {7: 3, 2: 2, 11: 3, 1: 3}
FIELD_WIDTHS = {code: OPERAND_BITS[name] for name, code in OPCODES.items()}


def encode_instruction(instruction):
    """Pack fields A and B into the prescribed number of little-endian bytes."""
    if instruction.a not in COMMAND_SIZES:
        raise ValueError(f"Unknown opcode: {instruction.a}")
    limit = (1 << FIELD_WIDTHS[instruction.a]) - 1
    if not MIN_OPERAND <= instruction.b <= limit:
        raise ValueError(f"Operand exceeds field range: {instruction.b}")
    value = instruction.a | (instruction.b << OPCODE_BITS)
    return value.to_bytes(COMMAND_SIZES[instruction.a], BYTE_ORDER)


def encode_program(program):
    """Concatenate encoded instructions without separators or headers."""
    return b"".join(encode_instruction(item) for item in program)


def format_bytes(data):
    """Format bytes as hexadecimal values matching the specification."""
    return ", ".join(f"0x{value:02X}" for value in data)
