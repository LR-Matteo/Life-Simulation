from monde.biome import Biome
from uuid import uuid4
class Cellule:

    def __init__(self,
                 biome = Biome.PLAINE, 
                 est_occupee_par=None
                 ):
        self.id = uuid4() 
        self.biome = biome
        self.est_occupee_par = est_occupee_par

    def __repr__(self):
        return f"Cellule avec biome {self.biome} et occupée par {self.est_occupee_par}"
    
    


