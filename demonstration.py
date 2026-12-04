import numpyToTypst as ntt
import numpy as np

m1 = np.matrix([[1.2456789, 2536012.15], [0.045231, 400]])
output = ntt.NumpyToTypst("output.typ", numberFormat=ntt.NumberFormat.ENGLISH)
output.export_to_typst(m1, "matrix1")
output.export_to_typst(m1, "matrix2")
