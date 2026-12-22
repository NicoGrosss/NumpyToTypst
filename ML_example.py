import numpy as np
from utils import FormatOptions
import numpyToTypst as ntt
import numpyToLatex as ntl

def fileToNP(filename):
    # reads csv file and returns its feature vector, the labels and the amount of features
    data = np.loadtxt(filename, delimiter=",")

    X = data[:, :-1]
    label = data[:, -1]

    column_vectors = [row.reshape(-1, 1) for row in X]
    return column_vectors, label, data.shape[1] - 1, np.unique(label)


def getMetrics(X, label, classes):
    mean = {}
    variance = {}
    numberOfClassMembers = {}
    for c in classes:
        mean[c] = np.zeros_like(X[0], dtype=np.float64)
        variance[c] = np.zeros_like(X[0], dtype=np.float64)
        numberOfClassMembers[c] = 0
    for pos in range(len(label)):
        mean[label[pos]] += X[pos]
        numberOfClassMembers[label[pos]] += 1
    for c in classes:
        mean[c] /= numberOfClassMembers[c]

    for pos, l in enumerate(label):
        variance[l] += (X[pos] - mean[l])**2
    for c in classes:
            variance[c] /= numberOfClassMembers[c]

    return mean, variance, numberOfClassMembers



# LDA Specific

def withinClassScatter(X, label, classes, mean):
    S_i= {}
    S_W = np.zeros((len(X[0]), len(X[0])), dtype=np.float64)
    for c in classes: S_i[c] = np.zeros((len(X[0]), len(X[0])), dtype=np.float64)
    for pos, x in enumerate(X):
        temp = np.dot((x - mean[label[pos]]), np.transpose(x - mean[label[pos]]))
        S_i[label[pos]] += temp
        S_W += temp
    return S_W


def betweenClassScatter(label, classes, mean, numberOfFeatures):
    m = 0
    for _, m_i in mean.items():
        m += m_i
    m /= len(classes)
    S_B = np.zeros((numberOfFeatures, numberOfFeatures))
    class_count = {}
    for c in classes: class_count[c] = 0
    for c in label:
        class_count[c] += 1
    for c in classes:
        S_B += class_count[c] * np.dot((mean[c] - m), np.transpose(mean[c] - m))

    return S_B


def getWeights(S_W, S_B, classes):
    # Solve generalized eigenproblem S_B v = lambda S_W v via Cholesky reduction
    L = np.linalg.cholesky(S_W)
    M = np.linalg.solve(L, np.linalg.solve(L, S_B).T)
    M = 0.5 * (M + M.T)
    eigenValues, eigenVectors_u = np.linalg.eigh(M)
    eigenVectors = np.linalg.solve(L.T, eigenVectors_u)

    idx = eigenValues.argsort()[::-1]
    eigenValues = eigenValues[idx]
    eigenVectors = eigenVectors[:, idx]

    W = eigenVectors[:, :2]
    return W, eigenValues, eigenVectors



def run_lda(filename):
    X, label, numberOfFeatures, classes = fileToNP(filename)

    mean, variance, numberOfClassMembers = getMetrics(X, label, classes)
    S_W = withinClassScatter(X, label, classes, mean)
    S_B = betweenClassScatter(label, classes, mean, numberOfFeatures)
    W, eigvals, eigvec = getWeights(S_W, S_B, classes)

    Xmat = np.hstack(X).T          # shape (N, n_features)
    Y = Xmat @ W                   # shape (N, k)
    centroids = np.array([(mean[c].T @ W).ravel() for c in classes])

    return {
        "S_W": S_W,
        "S_B": S_B,
        "W": W,
        "eigvals": eigvals,
        "eigvec": eigvec,
        "Y": Y,
        "centroids": centroids,
        "classes": classes,
        "n_samples": len(label),
        "n_features": numberOfFeatures,
    }


def LDA(filename):
    result = run_lda(filename)
    return result["W"], result["eigvec"]



if __name__ == "__main__":
    lda = run_lda("ML_Example/data1.csv")

    n_nonzero = len(lda["classes"]) - 1  # rank(S_B) <= C - 1 = 8
    top_eigvals = lda["eigvals"][:n_nonzero]
    lambda_top = float(top_eigvals[0])
    variance_captured = float(top_eigvals[:2].sum() / top_eigvals.sum() * 100.0)

    fmt = FormatOptions(
        group_size=3,
        group_separator=",",
        decimal_separator=".",
        float_precision=10,
        scientific_notation=True,
        low_ceiling=1e-2,
        high_ceiling=1e6,
    )

    exports = [
        ("lambdaTop", lambda_top),
        ("varianceCaptured", variance_captured),
        ("eigenvalues", top_eigvals),
        ("SWsub", lda["S_W"][:4, :4]),
        ("SBsub", lda["S_B"][:4, :4]),
        ("W", lda["W"]),
        ("classCentroids", lda["centroids"]),
        ("projectedSample", lda["Y"][:5]),
    ]

    typst_out = ntt.NumpyToTypst("ML_Example/output.typ", numberFormat=fmt, delimiter="[")
    latex_out = ntl.NumpyToLatex("ML_Example/output.tex", numberFormat=fmt, delimiter="[")

    for name, obj in exports:
        typst_out.export_to_typst(obj, name)
        latex_out.export_to_latex(obj, name)

    print("Generated ML_Example/output.typ and ML_Example/output.tex")
