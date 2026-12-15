from utils import NumberFormat
import numpy as np
import numpyToTypst as ntt
import numpyToLatex as ntl

# Mixed-scale 3x3 matrix (tiny, negative, thousands, millions)
m1 = np.array([
    [1.2456789e-4, -42.5, 2536012.15],
    [0.045231, 400.0, -12345.678],
    [np.pi, 1e-5, 987654.321],
])
# 4x5 exponential matrix: entry (l, m) = e^(m * l), spanning e^1 to e^20
m2 = np.exp(np.outer(np.arange(1, 5), np.arange(1, 6)))

typst_out = ntt.NumpyToTypst("examples/output.typ", numberFormat=NumberFormat.ENGLISH_SCIENTIFIC)
typst_out.export_to_typst(m1, "matrix1")
typst_out.export_to_typst(m2, "matrix2")

latex_out = ntl.NumpyToLatex("examples/output.tex", numberFormat=NumberFormat.ENGLISH_SCIENTIFIC)
latex_out.export_to_latex(m1, "matrixA")
latex_out.export_to_latex(m2, "matrixB")

print("Generated examples/output.typ and examples/output.tex")
