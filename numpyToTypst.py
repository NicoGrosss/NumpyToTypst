import numpy as np

class numpyToTypst:
    # allow for general formatting options, like which brackets around matrices
    def __init__(self, outputFile: str, numberFormat=None, delimeter="("):
        self.outputFile = outputFile
        self.numberFormat = numberFormat
        with open(self.outputFile, "w+") as out:
            print("// Some preamble", file=out)
    #todo save names to avoid duplicates
    # specify wanted format (number of digits, scientific notation etx)
    def formatNumber(number, format):
        match format:
            case None:
                return number
            case _:
                return number
    def save_matrix(self, matrix: np.matrix, name: str): # handle incompatible characters here
        name = ''.join(ch for ch in name if ch.isalnum() or ch == '_')
        if name == "":
            print("Name must only contain alphanumerical characters or _")
            return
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

m1 = np.matrix([[1, 2], [3, 4]])
ntt = numpyToTypst("output.typ")
ntt.save_matrix(m1, "matrix1")
