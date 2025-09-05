import numpy as np
random = np.random.default_rng()#this creates a random number generator object,looks cleaner this way
arr= random.integers(1,101,size=(5, 5)) # this generates a 5x5 matrix with random integers between 1 and 100(low is inclusive,high is exclusive)
print(arr)
for row in arr:#this runs a loop for each row in the matrix
    print('\t'.join(str(x) for x in row))#this joins each element of the row with a tab space(first we have to convert each element to string as the join function works with strings)
print("Max:", arr.max())
print("Min:", arr.min())
print("Mean:", arr.mean())
normalized = (arr - arr.min()) / (arr.max() - arr.min())
print("Normalized:\n")
for row in normalized:
    print('\t'.join(f"{x:.3f}" for x in row))#same as above(the .3f ensures that each x is printed just till first three decimal places)

flat_sorted = np.sort(arr.flatten())#flatten function just joins all elements to give a 1D array and then we sort it
print("Flattened and sorted:", flat_sorted)