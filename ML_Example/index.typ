#import "output.typ": (
  lambdaTop,
  varianceCaptured,
  eigenvalues,
  SWsub,
  SBsub,
  W,
  classCentroids,
  projectedSample,
)

#set page(paper: "a4", margin: (x: 1.8cm, y: 1.6cm))
#set text(font: "New Computer Modern", size: 10pt)
#set math.mat(delim: "[")
#set heading(numbering: "1.")

#text(size: 16pt, weight: "bold")[Linear Discriminant Analysis]

#v(4pt)

Multi-class Fisher LDA on `ML_Example/data1.csv` ($2,430$ samples, $20$ features, $9$ classes) maximizes $J(W) = tr((W^top S_W W)^(-1) (W^top S_B W))$ via the generalized eigenproblem $S_B w_k = lambda_k S_W w_k$. The largest eigenvalue is $lambda_1 = #lambdaTop$, and the top two discriminant axes capture $#varianceCaptured%$ of the total discriminant power.

= Scatter Matrices (Leading $4 times 4$ Blocks)

$ S_(W, 4 times 4) = #SWsub $

$ S_(B, 4 times 4) = #SBsub $

= Discriminant Spectrum & Projection

With $C = 9$ classes, $op("rank")(S_B) <= 8$. The top two eigenvectors form $W = [w_1, w_2]$ ($20 times 2$), projecting the features to 2D via $Y = X W$.

#v(6pt)

#grid(
  columns: (1fr, 1.15fr),
  gutter: 12pt,
  align(center)[
    *Projection Matrix $W$ ($20 times 2$)*
    #v(2pt)
    #set text(size: 8.8pt)
    $ W = #W $
  ],
  stack(
    spacing: 10pt,
    align(center)[
      *Non-Zero Eigenvalues $lambda$ ($8 times 1$)*
      #v(2pt)
      #set text(size: 8.8pt)
      $ lambda = #eigenvalues $
    ],
    align(center)[
      *Projected Class Centroids ($9 times 2$)*
      #v(2pt)
      #set text(size: 8.8pt)
      $ tilde(M) = #classCentroids $
    ],
    align(center)[
      *First 5 Projected Samples ($5 times 2$)*
      #v(2pt)
      #set text(size: 8.8pt)
      $ Y_(1..5) = #projectedSample $
    ],
  ),
)
