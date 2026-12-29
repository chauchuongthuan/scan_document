import json
import random
import numpy as np

def process_coffee_data(A_array, R_array):
    A_array_new = []
    for index, item_A in enumerate(A_array):
        item_A = item_A * (1 - 1/np.exp(1)) + R_array[index] * (1/np.exp(1))
        A_array_new.append(item_A)
    print("A_array:", [float(x) for x in A_array_new])
    print("===================================================")
    R_array_new = []
    for index, item_R in enumerate(R_array):
        item_R = item_R * (1 - 1/np.exp(1)) + A_array[index] * (1/np.exp(1))
        R_array_new.append(item_R)
    print("R_array:", [float(x) for x in R_array_new])
    
process_coffee_data(
    A_array=[-0.78,0.27,-0.05,0.62,-0.65,-0.42,0.35,-0.58,0.28,0.55,0.25,0,-0.15,0,-0.65,0.45,-0.55,-0.3,-0.4,0.7,-0.6,0,-0.2,-0.72,0.38,0.25,0.22,-0.18,0.15,-0.28,0.12,-0.45,0.31,-0.52,-0.38,-0.25],
    R_array=[0.78,-0.27,0.05,-0.62,0.65,0.42,-0.35,0.58,-0.28,-0.55,-0.25,0,0.15,0,0.65,-0.45,0.55,0.3,0.4,-0.7,0.6,0,0.2,0.72,-0.38,-0.25,-0.22,0.18,-0.15,0.28,-0.12,0.45,-0.31,0.52,0.38,0.25]
    # A_array=
    # R_array=  
    # A_array=
    # R_array=   
)
