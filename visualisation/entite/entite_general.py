# ==============================================================================
# CLASSE DE BASE POUR LES RENDUS (PATTERN ABSTRACT)
# ==============================================================================
import pygame
from abc import ABC, abstractmethod
from typing import Tuple

class RenduEntite(ABC):
    """
    Classe abstraite de base pour le rendu des entités.
    
    Cette classe définit l'interface commune que doivent implémenter
    toutes les classes de rendu (plantes, herbivores, etc.).
    
    Le pattern "Abstract Base Class" (ABC) garantit que toute sous-classe
    implémente la méthode `dessiner()`.
    
    Attributes:
        cell_size (int): Taille d'une cellule en pixels, utilisée pour
                         calculer les positions et proportions.
    """
    
    def __init__(self, cell_size: int):
        """
        Initialise le renderer avec la taille de cellule.
        
        Args:
            cell_size: Taille d'une cellule de la grille en pixels.
                      Toutes les proportions sont calculées relativement
                      à cette valeur.
        """
        self.cell_size = cell_size
    
    @abstractmethod
    def dessiner(self, surface: pygame.Surface, entite) -> None:
        """
        Méthode abstraite pour dessiner une entité.
        
        Chaque sous-classe DOIT implémenter cette méthode.
        
        Args:
            surface: La surface Pygame sur laquelle dessiner.
                    Généralement c'est l'écran principal (screen).
            entite: L'objet entité à dessiner (Plante, Herbivore, etc.)
        """
        pass
    
    def _interpoler_couleur(self, couleur1: Tuple[int, int, int], 
                            couleur2: Tuple[int, int, int], 
                            t: float) -> Tuple[int, int, int]:
        """
        Interpole linéairement entre deux couleurs.
        
        Utile pour créer des dégradés ou des transitions de couleur.
        
        Args:
            couleur1: Couleur de départ (R, G, B)
            couleur2: Couleur d'arrivée (R, G, B)
            t: Facteur d'interpolation entre 0.0 (couleur1) et 1.0 (couleur2)
        
        Returns:
            Tuple (R, G, B) de la couleur interpolée
        
        Example:
            >>> self._interpoler_couleur((255, 0, 0), (0, 0, 255), 0.5)
            (127, 0, 127)  # Violet (mélange rouge + bleu)
        """
        # Clamp t entre 0 et 1 pour éviter les débordements
        t = max(0.0, min(1.0, t))
        
        # Interpolation linéaire : resultat = a + t * (b - a)
        r = int(couleur1[0] + t * (couleur2[0] - couleur1[0]))
        g = int(couleur1[1] + t * (couleur2[1] - couleur1[1]))
        b = int(couleur1[2] + t * (couleur2[2] - couleur1[2]))
        
        return (r, g, b)
    
    def _assombrir_couleur(self, couleur: Tuple[int, int, int], 
                           facteur: int = 40) -> Tuple[int, int, int]:
        """
        Assombrit une couleur en soustrayant une valeur fixe.
        
        Utile pour créer des contours ou des ombres.
        
        Args:
            couleur: Couleur originale (R, G, B)
            facteur: Valeur à soustraire (défaut: 40)
        
        Returns:
            Tuple (R, G, B) de la couleur assombrie
        """
        return tuple(max(0, c - facteur) for c in couleur)
    
    def _eclaircir_couleur(self, couleur: Tuple[int, int, int], 
                           facteur: int = 60) -> Tuple[int, int, int]:
        """
        Éclaircit une couleur en ajoutant une valeur fixe.
        
        Utile pour créer des reflets ou des effets de brillance.
        
        Args:
            couleur: Couleur originale (R, G, B)
            facteur: Valeur à ajouter (défaut: 60)
        
        Returns:
            Tuple (R, G, B) de la couleur éclaircie
        """
        return tuple(min(255, c + facteur) for c in couleur)