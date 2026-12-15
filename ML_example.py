import numpy as np
import pandas as pd
from scipy.linalg import eigh
import numpyToTypst as ntt

def fileToNP(filename):
    # reads csv file and returns its feature vector, the labels and the amount of features
    df = pd.read_csv(filename, header=None)

    X = df.iloc[:, :-1].to_numpy()
    label = df.iloc[:, -1].to_numpy()
    
    column_vectors = [row.reshape(-1, 1) for row in X]
    return column_vectors, label, df.shape[1] - 1, np.unique(label)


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
    eigenValues, eigenVectors = eigh(S_B, S_W)

    
    idx = eigenValues.argsort()[::-1]   
    eigenValues = eigenValues[idx]
    eigenVectors = eigenVectors[:,idx]

    W = eigenVectors[:, :2]
    return W, eigenValues, eigenVectors



def LDA(filename):
    X, label, numberOfFeatures, classes= fileToNP(filename)

    mean, variance, numberOfClassMembers = getMetrics(X, label, classes)
    S_W = withinClassScatter(X, label, classes, mean)
    S_B = betweenClassScatter(label, classes, mean, numberOfFeatures)
    W , eigvals, eigvec = getWeights(S_W, S_B, classes)



    Xmat = np.hstack(X).T          # shape (N, n_features)
    Y = Xmat @ W                   # shape (N, k)

    return W, eigvec



W, eigvec = LDA("ML_Example/data1.csv")

print("W = \n")
print(W)

print("Largest eigenvector: \n")
print(eigvec[0])

print("Second largest eigenvector: \n")
print(eigvec[1])



typst_out = ntt.NumpyToTypst("ML_Example/ML.typ", numberFormat=ntt.NumberFormat.ENGLISH_SCIENTIFIC)
typst_out.export_to_typst(W, "W")
typst_out.export_to_typst(eigvec[0], "w_1")
typst_out.export_to_typst(eigvec[0], "w_2")
