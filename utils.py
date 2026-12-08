import math
from dataclasses import dataclass
from enum import Enum
import numpy as np

@dataclass
class FormatOptions:
    group_size: int = 3                 # Size of number packs (3,4, all, etc.)
    group_separator: str = "\u00a0"          # Separator between number packs (space, comma, etc.)
    decimal_separator: str = "."        # Decimal separator (comma, dot, etc.) 
    float_precision: int = 2            # Number of decimal places for float formatting
    scientific_notation: bool = False   # Whether to use scientific notation for large/small numbers
    low_ceiling : float = 1e-3          # Lower threshold for scientific notation
    high_ceiling : float = 1e6          # Upper threshold for scientific notation

class NumberFormat(Enum):
    ENGLISH = FormatOptions(group_size=3, group_separator=",", decimal_separator=".")
    FRENCH = FormatOptions(group_size=3, group_separator="\u00a0", decimal_separator=",")
    MANDARIN = FormatOptions(group_size=4, group_separator="\u00a0", decimal_separator=".")
    ENGLISH_SCIENTIFIC = FormatOptions(group_size=3, group_separator=",", decimal_separator=".", scientific_notation=True)
    FRENCH_SCIENTIFIC = FormatOptions(group_size=3, group_separator="\u00a0", decimal_separator=",", scientific_notation=True)
    MANDARIN_SCIENTIFIC = FormatOptions(group_size=4, group_separator="\u00a0", decimal_separator=".", scientific_notation=True)


def format_number(value: float, format_option: FormatOptions | NumberFormat | str) -> str:
    if isinstance(format_option, str):
        return format(value, format_option)
    if isinstance(format_option, NumberFormat):
        options = format_option.value
    elif isinstance(format_option, FormatOptions):
        options = format_option
    else:
        raise TypeError("numberFormat must be a NumberFormat, FormatOptions, or format string")

    if isinstance(value, (bool, np.bool_)):
        return str(value)
    if not math.isfinite(value):
        return str(value)

    if options.scientific_notation and value != 0 and (abs(value) < options.low_ceiling or abs(value) > options.high_ceiling):
        return f"{value:.{options.float_precision}e}".replace(".", options.decimal_separator)

    formatted = f"{value:.{options.float_precision}f}"
    if "." in formatted:
        integer_part, decimal_part = formatted.split(".")
        integer_part = split_integer_group(integer_part, options.group_size, options.group_separator)
        return f"{integer_part}{options.decimal_separator}{decimal_part}"
    return split_integer_group(formatted, options.group_size, options.group_separator)

def split_integer_group(integer: str, group_size: int, group_separator: str) -> str:
    sign = "-" if integer.startswith("-") else ""
    digits = integer[1:] if sign else integer
    if group_size <= 0 or len(digits) <= group_size:
        return integer

    groups = [
        digits[max(0, i - group_size):i] for i in range(len(digits), 0, -group_size)
    ]
    return sign + group_separator.join(reversed(groups))
