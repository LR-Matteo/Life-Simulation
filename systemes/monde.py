import numpy as np
from core.enums import BiomeIdx

class MondeSysteme:
    """Gère la grille du monde et les biomes."""
    
    def __init__(self, largeur: int, hauteur: int, rng: np.random.Generator):
        self.largeur = largeur
        self.hauteur = hauteur
        self.rng = rng
        
        # Grille des biomes
        self.biomes = np.zeros((hauteur, largeur), dtype=np.int8)
        
        # Occupation (-1 = libre)
        self.occupation = np.full((hauteur, largeur), -1, dtype=np.int32)
    
    def generer_biomes_bandes_verticales(self, biomes_actifs: list[BiomeIdx]) -> None:
        """Génère des biomes en bandes verticales."""
        nb = len(biomes_actifs)
        largeur_bande = self.largeur // nb
        
        for i, biome in enumerate(biomes_actifs):
            x_start = i * largeur_bande
            x_end = (i + 1) * largeur_bande if i < nb - 1 else self.largeur
            self.biomes[:, x_start:x_end] = biome
    
    def generer_biomes_bandes_horizontales(self, biomes_actifs: list[BiomeIdx]) -> None:
        """Génère des biomes en bandes horizontales."""
        nb = len(biomes_actifs)
        hauteur_bande = self.hauteur // nb
        
        for i, biome in enumerate(biomes_actifs):
            y_start = i * hauteur_bande
            y_end = (i + 1) * hauteur_bande if i < nb - 1 else self.hauteur
            self.biomes[y_start:y_end, :] = biome
    
    def get_biome(self, x: int, y: int) -> int:
        """Retourne l'index du biome."""
        return int(self.biomes[y, x])
    
    def est_valide(self, x: int, y: int) -> bool:
        """Vérifie si les coordonnées sont valides."""
        return 0 <= x < self.largeur and 0 <= y < self.hauteur
    
    def est_libre(self, x: int, y: int) -> bool:
        """Vérifie si une cellule est libre."""
        return self.occupation[y, x] == -1
    
    def occuper(self, x: int, y: int, idx: int) -> None:
        """Occupe une cellule par une plante."""
        self.occupation[y, x] = idx