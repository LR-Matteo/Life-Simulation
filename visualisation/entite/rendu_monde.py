# ==============================================================================
# CLASSE DE RENDU POUR LE MONDE (BIOMES)
# ==============================================================================

from monde.biome import Biome
import pygame
from typing import Optional, List

BIOME_COLORS = {
    'plaine': (124, 179, 66),    # Vert clair - prairie tempérée
    'desert': (232, 185, 49),    # Jaune sable - climat aride
    'marais': (45, 90, 61)       # Vert foncé - zone humide
}


class RenduMonde:
    """
    Gère le rendu du monde : grille et biomes.
    
    Cette classe crée une surface de cache pour les biomes afin d'optimiser
    les performances. Les biomes ne changent pas, donc on les dessine une
    seule fois et on réutilise cette surface à chaque frame.
    
    Attributes:
        largeur (int): Nombre de cellules en largeur
        hauteur (int): Nombre de cellules en hauteur
        cell_size (int): Taille d'une cellule en pixels
        surface_cache (Surface): Surface pré-rendue des biomes
    """
    
    def __init__(self, largeur: int, hauteur: int, cell_size: int):
        """
        Initialise le renderer du monde.
        
        Args:
            largeur: Nombre de colonnes de la grille
            hauteur: Nombre de lignes de la grille
            cell_size: Taille d'une cellule en pixels
        """
        self.largeur = largeur
        self.hauteur = hauteur
        self.cell_size = cell_size
        
        # Surface de cache (créée lors du premier rendu)
        self.surface_cache: Optional[pygame.Surface] = None
    
    def creer_cache(self, grille_biomes: List[List[Biome]]) -> None:
        """
        Crée la surface de cache avec tous les biomes pré-rendus.
        
        Cette méthode doit être appelée une fois après avoir généré
        les biomes. Elle crée une surface statique qui sera simplement
        copiée à chaque frame (très rapide).
        
        Args:
            grille_biomes: Matrice 2D des biomes [ligne][colonne]
        """
        # Calculer les dimensions en pixels
        largeur_px = self.largeur * self.cell_size
        hauteur_px = self.hauteur * self.cell_size
        
        # Créer une nouvelle surface
        self.surface_cache = pygame.Surface((largeur_px, hauteur_px))
        
        # Parcourir chaque cellule et la dessiner
        for y, ligne in enumerate(grille_biomes):
            for x, biome in enumerate(ligne):
                self._dessiner_cellule(x, y, biome)
    
    def _dessiner_cellule(self, x: int, y: int, biome: Biome) -> None:
        """
        Dessine une cellule de biome sur le cache.
        
        Args:
            x: Colonne (0 à largeur-1)
            y: Ligne (0 à hauteur-1)
            biome: Le biome de cette cellule
        """
        # Récupérer la couleur du biome
        couleur = BIOME_COLORS.get(biome.value, (128, 128, 128))
        
        # Calculer le rectangle de la cellule
        rect = pygame.Rect(
            x * self.cell_size,      # Position X en pixels
            y * self.cell_size,      # Position Y en pixels
            self.cell_size,          # Largeur
            self.cell_size           # Hauteur
        )
        
        # Dessiner le fond de la cellule
        pygame.draw.rect(self.surface_cache, couleur, rect)
        
        # Dessiner une bordure légèrement plus foncée
        # Cela permet de voir la grille
        couleur_bordure = tuple(max(0, c - 20) for c in couleur)
        pygame.draw.rect(self.surface_cache, couleur_bordure, rect, 1)
    
    def dessiner(self, surface: pygame.Surface) -> None:
        """
        Copie le cache des biomes sur la surface cible.
        
        Cette opération est très rapide car c'est une simple copie
        de pixels (blit = Block Image Transfer).
        
        Args:
            surface: Surface cible (généralement l'écran)
        """
        if self.surface_cache:
            # blit(source, position) copie source sur surface à la position donnée
            surface.blit(self.surface_cache, (0, 0))