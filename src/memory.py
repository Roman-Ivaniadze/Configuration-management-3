"""Unified memory for machine instructions and integer data."""

from src.instruction import MIN_OPERAND, OPERAND_BITS

MEMORY_SIZE = 1 << OPERAND_BITS["WRITE"]
EMPTY_VALUE = 0


def check_address(address):
    """Reject addresses outside the virtual machine memory."""
    if not MIN_OPERAND <= address < MEMORY_SIZE:
        raise ValueError(f"Invalid memory address: {address}")


def create_memory(code):
    """Place program bytes at address zero in zero-filled shared memory."""
    if len(code) > MEMORY_SIZE:
        raise ValueError("Program exceeds memory size")
    memory = [EMPTY_VALUE] * MEMORY_SIZE
    memory[:len(code)] = code
    return memory


def read_value(memory, address):
    """Read a cell after validating its address."""
    check_address(address)
    return memory[address]


def write_value(memory, address, value):
    """Store an integer value in a validated memory cell."""
    check_address(address)
    memory[address] = value
