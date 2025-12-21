import numpy as np
import matplotlib.pyplot as plt
from core.enums import BiomeIdx
class Graphique:

    def moyenne_n(self, liste: np.ndarray, n: int = 24):
        v = (len(liste) // n ) * n
        l = liste[:v]
        return l.reshape(-1, n).mean(axis = 1)


    def plantes_vivantes_biomes(self, nbs_plantes: np.ndarray):
        y = nbs_plantes.T
        new_y = []
        for i in range(len(y)):
            new_y.append(self.moyenne_n(np.array(y[i])))
        x = np.arange(len(new_y[0]))
        new_y = np.array(new_y)
        for biome in BiomeIdx:
            plt.plot(x, new_y[biome.value], label=f"Biome {biome.name}")
            plt.legend()
        plt.show()

    def plantes_rs_biomes(self, r_soleil: np.ndarray):
        y = r_soleil.T
        new_y = []
        for i in range(len(y)):
            new_y.append(self.moyenne_n(np.array(y[i])))
        x = np.arange(len(new_y[0]))
        new_y = np.array(new_y)
        for biome in BiomeIdx:
            plt.plot(x, new_y[biome.value], label=f"Biome {biome.name}")
            plt.legend()
        plt.show()