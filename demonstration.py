import numpyToTypst as output
import numpy as np

m1 = np.matrix([[1, 2], [3, 4]])
output = output.numpyToTypst("output.typ")
output.save_matrix(m1, "matrix1")