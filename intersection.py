import numpy as np

list1=np.random.randint(1,101,size=10).tolist()
list2=np.random.randint(1,101,size=10).tolist()
print("List 1:",list1)
print("List 2:",list2)
intersection = set(list1) & set(list2)#converting list to set removes all duplicates and then intersection set is created
print(list(intersection))