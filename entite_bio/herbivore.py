from dataclasses import dataclass
from typing import Tuple

@dataclass
class Herbivore:
    """
    Représente un herbivore dans la simulation.
    
    Contrairement aux plantes qui sont sur une grille, les herbivores
    ont des positions en coordonnées pixel (float) pour permettre un
    mouvement fluide.
    
    Attributes:
        x (float): Position X en pixels (pas en cellules de grille)
        y (float): Position Y en pixels
        direction (float): Angle de déplacement en radians (0 = droite, π/2 = bas)
        energie (float): Niveau d'énergie (0 = mort)
        vitesse (float): Vitesse de déplacement en pixels par frame
    
    Note:
        Les radians vont de 0 à 2π :
        - 0 = droite (→)
        - π/2 = bas (↓)
        - π = gauche (←)
        - 3π/2 = haut (↑)
    """
    x: float                    
    y: float                    
    direction: float            
    energie: float
    vitesse: float = 2.0
    
    def get_grid_pos(self, CELL_SIZE) -> Tuple[int, int]:
        """
        Convertit la position pixel en position grille.
        
        Utile pour savoir sur quelle cellule se trouve l'herbivore
        (par exemple pour vérifier le biome ou les plantes à proximité).
        
        Returns:
            Tuple (colonne, ligne) sur la grille
        """
        return (int(self.x // CELL_SIZE), int(self.y // CELL_SIZE))