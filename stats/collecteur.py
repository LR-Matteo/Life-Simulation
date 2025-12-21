import numpy as np
class CollecteurStats:


    def __init__(self):
        self.nbs_plantes = [] # (Biome, valeur)
        self.r_soleil = []

    

    def collecter(self, nbs_plantes, r_soleil):
        self.nbs_plantes.append(nbs_plantes)
        self.r_soleil.append(r_soleil)