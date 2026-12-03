import json
import os
from pathlib import Path


class Style:
    """ANSI color codes for clean terminal UI (standard library only)."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    MAGENTA = "\033[95m"
    BLUE = "\033[94m"


def enable_windows_ansi() -> None:
    """Enable ANSI escape sequences on Windows terminals."""
    if os.name == "nt":
        os.system("")


def read_int_in_range(prompt: str, min_val: int, max_val: int) -> int:
    """Read and validate an integer within [min_val, max_val]."""
    while True:
        raw = input(prompt).strip()
        if not raw:
            print(f"{Style.YELLOW}[!] Input cannot be empty. Please enter a number ({min_val}-{max_val}).{Style.RESET}")
            continue
        try:
            value = int(raw)
        except ValueError:
            print(f"{Style.RED}[!] '{raw}' is not a valid number. Enter {min_val}-{max_val}.{Style.RESET}")
            continue
        if value < min_val or value > max_val:
            print(f"{Style.RED}[!] Out of range. Please choose between {min_val} and {max_val}.{Style.RESET}")
            continue
        return value


def read_non_empty_text(prompt: str) -> str:
    """Read non-empty text input."""
    while True:
        raw = input(prompt).strip()
        if not raw:
            print(f"{Style.YELLOW}[!] This field cannot be empty. Try again.{Style.RESET}")
            continue
        return raw
    