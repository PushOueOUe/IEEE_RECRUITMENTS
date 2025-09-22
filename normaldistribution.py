import numpy as np
import matplotlib.pyplot as plt

rng = np.random.default_rng()
data = rng.normal(0.0,1.0, size=1000) #mean is 0.0 and variance is 1.0
x = np.arange(len(data))

plt.figure()
plt.scatter(x, data)
plt.xlabel("Index")  #X axis is labeled as index
plt.ylabel("Value")  #Y axis is labeled as Value
plt.title("Scatter of 1000 Samples from Normal Distribution") #name of graph

plt.savefig("normal_scatter.png", dpi=50, bbox_inches="tight") #dpi is dots per inches; tight ensures no large blank margins
plt.show()