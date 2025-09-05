import numpy as np

rng = np.random.default_rng()
mat = rng.integers(low=1, high=101, size=(5, 5))

print("Original 5x5 matrix:")
print(mat)
mid = mat[1:4, 1:4]
print("\nMiddle 3x3 submatrix:")
print(mid)
first_row = mid[0, :]
last_col = mid[:, -1]
print("\nFirst row of 3x3:", first_row)
print("Last column of 3x3:", last_col)

dot_val = np.dot(first_row, last_col)
print("\nDot product (first row · last column):", dot_val)