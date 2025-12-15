import numpy as np
import random
from monde.biome import Biome
class Plante:

    def __init__(self, coord: tuple[int, int], biome: Biome, energie_initale: int = 100, resistance_soleil: int = 1, resistance_pluie: int = 1, est_vivante: bool = True):

        self.id = (10**10)*round(np.random.uniform(0, 1), 10)
        self.coord = coord
        self.energie_initiale = energie_initale
        self.energie_actuelle = energie_initale
        self.resistance_soleil = resistance_soleil
        self.resistance_pluie = resistance_pluie
        self.seuil_opti_soleil = 0.5*resistance_soleil
        self.seuil_opti_pluie = 0.5*resistance_pluie
        self.est_vivante = est_vivante
        self.biome = biome
        self.age = 0

    def maj_energie(self, soleil: float, pluie: float, gain_max: int, alpha: float,
                     contrainte_metabolique: float, energie_max: int, age_max: int):
        self.viellir(age_max=age_max)
        stress = abs(self.seuil_opti_soleil - soleil) + abs(self.seuil_opti_pluie - pluie)
        if stress < 0.1:
            stress = -0.1/stress
        self.energie_actuelle += gain_max - alpha*stress - contrainte_metabolique*(1 + self.age/age_max)
        self.energie_actuelle = min(self.energie_actuelle, energie_max)
        if self.energie_actuelle <= 0:
            self.est_vivante = False

    def mutation(self,  proba_mutation: float, sigma_mutation: float) -> float:
        if random.random() > proba_mutation:
            return self.resistance_soleil
        
        delta = random.gauss(mu=0, sigma=sigma_mutation)
        r_s = self.resistance_soleil + delta
        r_s = max(0,min(2, r_s))
        return r_s
    

    def viellir(self, age_max: int):
        self.age += 1
        if self.age > age_max:
            self.est_vivante = False

    def get_color(self) -> tuple[int, int, int]:
        """
        Retourne la couleur de la plante selon sa résistance.
        R_soleil = 0 → Bleu (résiste à la pluie)
        R_soleil = 2 → Jaune/Orange (résiste au soleil)
        """
        t = self.resistance_soleil / 2  # Normalise entre 0 et 1
        
        # Interpolation bleu → vert → jaune
        if t < 0.5:
            # Bleu vers Vert
            r = int(59 + t * 2 * (124 - 59))
            g = int(130 + t * 2 * (179 - 130))
            b = int(246 + t * 2 * (66 - 246))
        else:
            # Vert vers Jaune
            t2 = (t - 0.5) * 2
            r = int(124 + t2 * (234 - 124))
            g = int(179 + t2 * (179 - 179))
            b = int(66 + t2 * (8 - 66))
        
        return (r, g, b)

    


    



