import numpy as np
import unicodedata
from utils import format_number, FormatOptions, NumberFormat, render_np_object


LATEX_DELIMITER_ENVS = {
    "(": "pmatrix",
    "[": "bmatrix",
    "{": "Bmatrix",
    "|": "vmatrix",
    "||": "Vmatrix",
}

RESERVED_LATEX_NAMES = {
    "begin", "end", "newcommand", "renewcommand", "providecommand",
    "def", "let", "input", "include", "usepackage", "documentclass",
    "matrix", "pmatrix", "bmatrix", "Bmatrix", "vmatrix", "Vmatrix",
    "ensuremath", "text", "frac", "sqrt", "left", "right",
}

LATEX_PREAMBLE = """
% This file was generated using the numpyToTypst library
% Requires \\usepackage{amsmath} in your LaTeX preamble.
% To use the defined objects in a LaTeX file, include:
% \\input{<filename>}
%
% To use the objects, use
% \\<objectname>
% or in math mode:
% $... \\<objectname> ...$
"""


class NumpyToLatex:

    def __init__(self, outputFile: str, numberFormat: FormatOptions | NumberFormat | str = "", delimiter: str = "("):
        self.outputFile = outputFile
        self.numberFormat = numberFormat
        self.elements = []
        if isinstance(delimiter, str) and delimiter in LATEX_DELIMITER_ENVS:
            self.matrix_env = LATEX_DELIMITER_ENVS[delimiter]
        else:
            print("Invalid delimiter, using standard value!")
            self.matrix_env = "pmatrix"
        with open(self.outputFile, "w+", encoding="utf-8") as out:
            print(LATEX_PREAMBLE, file=out)
            print("\n", file=out)

    def _format_value(self, value) -> str:
        # LaTeX math mode ignores raw spaces and treats % as a comment.
        return (
            format_number(value, self.numberFormat)
            .replace("\u00a0", r"\,")
            .replace(" ", r"\,")
            .replace("%", r"\%")
        )

    def _nd_array_to_string(self, np_object, name: str) -> str:
        rows = [
            "\t" + " & ".join(self._format_value(y) for y in np.asarray(x).flat)
            for x in np_object
        ]
        body = " \\\\\n".join(rows)
        return (
            f"% {name}\n"
            f"\\newcommand{{\\{name}}}{{\\ensuremath{{%\n"
            f"\\begin{{{self.matrix_env}}}\n"
            f"{body}\n"
            f"\\end{{{self.matrix_env}}}%\n"
            f"}}}}\n\n"
        )

    def _numerical_to_string(self, np_object, name: str) -> str:
        return f"% {name}\n\\newcommand{{\\{name}}}{{\\ensuremath{{{self._format_value(np_object)}}}}}\n\n"

    def _is_valid_latex_name(self, name: str) -> bool:
        # shortcut: blocks common LaTeX macros only; can still collide with other built-ins like \v or \c, upgrade if full LaTeX symbol checking is needed
        if not name or not name.isalpha():
            return False
        return name not in RESERVED_LATEX_NAMES

    def export_to_latex(self, np_object, name: str) -> bool:
        name = unicodedata.normalize("NFKD", name)
        name = "".join(ch for ch in name if ch.isascii() and ch.isalnum())
        if not self._is_valid_latex_name(name):
            print("Name must only contain ASCII letters (a-z, A-Z) and not be a reserved LaTeX command")
            return False
        if name in self.elements:
            print("Object with name " + name + " already exists, please change name!")
            return False

        output = render_np_object(
            np_object, name, self._nd_array_to_string, self._numerical_to_string, "latex"
        )
        if output is None:
            return False
        self.elements.append(name)
        with open(self.outputFile, "a", encoding="utf-8") as file:
            print(output, file=file)
        return True
