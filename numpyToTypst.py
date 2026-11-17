import numpy as np

preamble = """
// This file was generated using the numpyToTypst library
// To use the defined objects in different typst file, include the following:
// #import <"filename"> as <name>
//
// To use the objects, use 
// #<name>.<objectname>
// or in math mode:
// $... <name>.<objectname> ... $
"""
class numpyToTypst:
    # allow for general formatting options, like which brackets around matrices
    def __init__(self, outputFile: str, numberFormat=None, delimeter="("):
        self.outputFile = outputFile
        self.numberFormat = numberFormat
        self.elements = []
        with open(self.outputFile, "w+") as out:
            print(preamble, file=out)
    # specify wanted format (number of digits, scientific notation etx)
    def formatNumber(number, format):
        match format:
            case None:
                return number
            case _:
                return number

            
    def save_matrix(self, matrix: np.matrix, name: str):
        name = ''.join(ch for ch in name if ch.isalnum() or ch == '_')
        if name == "":
            print("Name must only contain alphanumerical characters or _")
            return False
        if name in self.elements:
            print("Object with name " + name + " already exists, please change name!")
            return False
        self.elements.append(name)
        output = "// " + name + "\n"
        
        output += "#let " + name + " = $mat(\n"
        for x in matrix:
            output += "\t"
            for y in x.flat:
                output += str(y) + ","
            output = output[:-1] # removing trailing comma
            output += ";\n"
        output += ")$ \n\n"
        with open(self.outputFile, "a") as file:
            print(output, file=file)
        return True
