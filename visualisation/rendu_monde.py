"""Rendu des biomes avec effets météo."""

import pygame
import numpy as np
from config.constantes import BIOME_COULEURS, NB_BIOMES
from systemes.monde import MondeSysteme
from systemes.meteo import MeteoSysteme

class RenduMonde:
    """Gère le rendu des biomes avec effets météo."""
    
    def __init__(self, monde: MondeSysteme, cell_size: int):
        self.monde = monde
        self.cell_size = cell_size
        
        self.largeur_px = monde.largeur * cell_size
        self.hauteur_px = monde.hauteur * cell_size
        
        # Surface de cache
        self.surface_cache = pygame.Surface((self.largeur_px, self.hauteur_px))
        
        # Couleurs actuelles par biome (modifiées par météo)
        self.couleurs_actuelles = list(BIOME_COULEURS)
        
        self._creer_cache()
    
    def maj_couleurs_meteo(self, meteo: MeteoSysteme) -> None:
        """Met à jour les couleurs selon la météo."""
        soleil = meteo.get_soleil()
        nuage = meteo.get_nuage()
        pluie = meteo.get_pluie()
        
        for i in range(NB_BIOMES):
            r, g, b = BIOME_COULEURS[i]
            
            # Effet soleil : éclaircit
            bonus = int(soleil[i] * 25)
            
            # Effet nuage : grise
            facteur_gris = nuage[i] * 0.3
            gris = 128
            r = int(r * (1 - facteur_gris) + gris * facteur_gris)
            g = int(g * (1 - facteur_gris) + gris * facteur_gris)
            b = int(b * (1 - facteur_gris) + gris * facteur_gris)
            
            # Effet pluie : assombrit et bleutée
            malus = int(pluie[i] * 25)
            r = max(0, r - malus + bonus)
            g = max(0, g - malus + bonus)
            b = min(255, b + int(pluie[i] * 15) + bonus)
            
            self.couleurs_actuelles[i] = (
                min(255, r),
                min(255, g),
                min(255, b)
            )
        
        self._creer_cache()
    
    def _creer_cache(self) -> None:
        """Crée la surface de cache."""
        for y in range(self.monde.hauteur):
            for x in range(self.monde.largeur):
                biome_idx = self.monde.biomes[y, x]
                couleur = self.couleurs_actuelles[biome_idx]
                
                rect = pygame.Rect(
                    x * self.cell_size,
                    y * self.cell_size,
                    self.cell_size,
                    self.cell_size
                )
                
                pygame.draw.rect(self.surface_cache, couleur, rect)
                couleur_bordure = tuple(max(0, c - 15) for c in couleur)
                pygame.draw.rect(self.surface_cache, couleur_bordure, rect, 1)
    
    def dessiner(self, surface: pygame.Surface) -> None:
        """Copie le cache sur la surface cible."""
        surface.blit(self.surface_cache, (0, 0))