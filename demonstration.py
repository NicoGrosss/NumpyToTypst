import numpyToTypst as output
import numpy as np

m1 = np.matrix([[1.2456789, 2], [3, 400]])
output = output.numpyToTypst("output.typ", numberFormat=".2f")
output.save_matrix(m1, "matrix1")
output.save_matrix(m1, "matrix1")
