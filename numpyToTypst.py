import numbers
import numpy as np
import unicodedata
from utils import format_number, FormatOptions, NumberFormat


ALLOWED_DELIMITERS = ["(", "[", "{", "|", "||"]


PREAMBLE = """
// This file was generated using the numpyToTypst library
// To use the defined objects in different typst file, include the following:
// #import <"filename"> as <name>
//
// To use the objects, use
// #<name>.<objectname>
// or in math mode:
// $... <name>.<objectname> ... $
"""


class NumpyToTypst:

    def __init__(self, outputFile: str, numberFormat: FormatOptions | NumberFormat | str = "", delimiter="("):
        # creates the output file with preamble and sets formatting options
        self.outputFile = outputFile
        self.numberFormat = numberFormat
        self.elements = []
        with open(self.outputFile, "w+") as out:
            print(PREAMBLE, file=out)
            if isinstance(delimiter, str) and len(delimiter) == 1 and delimiter in ALLOWED_DELIMITERS:
                print("#set math.mat(delim: \"" + delimiter + "\")", file=out)
            else:
                print("Invalid delimiter, using standard value!")
            print("\n", file=out)

    def _nd_array_to_string(self, np_object, name: str):
        output = "// " + name + "\n"
        
        output += "#let " + name + " = $mat(\n"
        for x in np_object:
            output += "\t"
            for y in x.flat:
                output += "\"" + format_number(y, self.numberFormat)+ "\","
            output = output[:-1]  # removing trailing comma
            output += ";\n"
        output += ")$ \n\n"
        return output


    def _numerical_to_string(self, np_object, name: str):
        output = "// " + name + "\n"
        output += "#let " + name + " = $" + format_number(np_object, self.numberFormat) + "$"
        output += "\n\n"
        return output


    def _is_numerical(self, np_object):
        if isinstance(np_object, (bool, np.bool_)):
            return False
        value = np.asarray(np_object)
        if isinstance(np_object, numbers.Number):
            return True
        return value.ndim == 0 and np.issubdtype(value.dtype, np.number)

    def _is_valid_typst_name(self, name: str):
        if name == "":
            return False
        if name[0].isdigit() or name[0] == "-":
            return False
        if name in ["let", "set", "import", "as", "math", "mat", "none", "if", "for"]:
            return False
        return True

    def export_to_typst(self, np_object, name: str):
        # adds matrix to the output file
        name = ''.join(ch for ch in name if ch.isalnum() or ch == '_')
        name = unicodedata.normalize('NFKD', name)
        if self._is_valid_typst_name(name) is False:
            print("Name must only contain alphanumerical characters or _")
            return False
        if name in self.elements:
            print("Object with name "
                  + name
                  + " already exists, please change name!")
            return False

        output = ""
        
        if isinstance(np_object, np.ndarray) and np_object.ndim == 0:
            np_object = np_object.item()
        if isinstance(np_object, np.ndarray):
            if np_object.size == 0:
                print("Object " + name + " is empty and will therefore be skipped!")
                return False
            if len(np_object.shape) <= 2:
                output = self._nd_array_to_string(np_object, name)
            else:
                print("Object " + name + " has too high dimensionality and will therefore be skipped!")
                return False
        elif self._is_numerical(np_object):
            output = self._numerical_to_string(np_object, name)
        else:
            print("Unsupported datatype for saving to typst. Use either nd array with <= 2 dimensions or numerical datatype!")
            return False
        self.elements.append(name)
        with open(self.outputFile, "a") as file:
            print(output, file=file)
        return True

