```
Human labels: 10 rows, 4 kept / 6 broken

               TP FP FN TN  acc  prec rec
judge agent     4  1  0  5 0.90 0.80 1.00
cosine >= 0.85  2  2  2  4 0.60 0.50 0.50

FP of judge agent: id 2 (t1 char 0.2, cos 0.965) - human says broken
FP of cosine >= 0.85: id 2 (t1 char 0.2, cos 0.965) - human says broken
FP of cosine >= 0.85: id 3 (t1 char 0.4, cos 0.915) - human says broken

Agrees more with the humans: judge agent
```
