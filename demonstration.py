import numpyToTypst as output
import numpy as np
from utils import NumberFormat

m1 = np.matrix([[1.2456789, 2536012.15], [0.045231, 400]])
number_format = NumberFormat.ENGLISH
output = output.NumpyToTypst("output.typ", numberFormat=number_format)
output.export_to_typst(m1, "matrix1")
output.export_to_typst(m1, "matrix2")