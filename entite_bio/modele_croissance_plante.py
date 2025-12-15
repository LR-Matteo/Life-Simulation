import numpy as np
import random

class ModeleDevPlante:

    
    def nb_graine(self, energie_actuelle: float, energie_initiale: int, k: int) -> int:
        l = k * (energie_actuelle/energie_initiale)
        return np.random.poisson(lam=l)
    
    def nb_case_effet_vent(self, vent: float, k: int):
        if vent <= 0:
            vent = 0.001
        l = k*vent
        return 1 + np.random.poisson(lam=l)
    


    
