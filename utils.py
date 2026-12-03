from dataclasses import dataclass
from enum import Enum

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


def format_number(value: float, format_option: FormatOptions | NumberFormat) -> str:
    options = format_option.value if isinstance(format_option, NumberFormat) else format_option
    if options.scientific_notation and (abs(value) < options.low_ceiling or abs(value) > options.high_ceiling):
        formatted = f"{value:.6e}"
        formatted = formatted.replace(".", options.decimal_separator)
    else:
        formatted = f"{value:.{options.float_precision}f}"
        formatted = formatted.replace(".", options.decimal_separator)
        if options.decimal_separator in formatted:
            integer_part, decimal_part = formatted.split(options.decimal_separator)
            integer_part = split_integer_group(integer_part, options.group_size, options.group_separator)
            formatted = f"{integer_part}.{decimal_part}"

    return formatted

def split_integer_group(integer: str, group_size: int, group_separator: str) -> str:
    if len(integer) <= group_size:
        return integer

    sign = ""
    if integer.startswith("-"):
        sign, integer = "-",integer[1:]

    groups = [
        integer[max(0,i-group_size):i] for i in range(len(integer), 0, -group_size)
    ]
    return sign + group_separator.join(reversed(groups))