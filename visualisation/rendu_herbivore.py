import pygame
import numpy as np
from systemes.herbivore import HerbivoreSysteme


class RenduHerbivore:
    """
    Classe responsable UNIQUEMENT du rendu graphique des herbivores.
    Aucune logique de simulation ici.
    """

    def __init__(self, cell_size: int, nb_tailles: int = 5):
        """
        Initialise le renderer et pré-génère les sprites.

        cell_size : taille d'une cellule de la grille (en pixels)
        nb_tailles : nombre de tailles de sprite possibles
        """

        # Taille d'une cellule de la grille (ex : 32px)
        self.cell_size = cell_size

        # Nombre de tailles différentes pour le sprite
        self.nb_tailles = nb_tailles

        # Cache de sprites : index = taille_idx → Surface
        self.sprites: list[pygame.Surface] = []

        # Génération du cache
        self._generer_sprites()


    def _generer_sprites(self):
        """
        Pré-génère les sprites pour toutes les tailles possibles.
        Cette fonction est appelée UNE SEULE FOIS.
        """

        self.sprites = []

        for t_idx in range(self.nb_tailles):
            # Facteur de taille entre 0.4 et 1.0
            facteur = 0.4 + (t_idx / (self.nb_tailles - 1)) * 0.6

            # Taille réelle du sprite en pixels
            taille_px = int(self.cell_size * facteur)

            # Création du sprite
            sprite = self._creer_sprite(taille_px)

            # Stockage dans le cache
            self.sprites.append(sprite)


    def _creer_sprite(self, taille_px: int) -> pygame.Surface:
        """
        Crée un sprite circulaire représentant un herbivore.

        taille_px : taille du sprite en pixels
        """

        # Surface transparente carrée
        sprite = pygame.Surface((taille_px, taille_px), pygame.SRCALPHA)

        # Centre du sprite
        cx = taille_px // 2
        cy = taille_px // 2

        # Rayon du cercle (40% de la taille)
        rayon_corps = int(taille_px * 0.3)
        rayon_tete = int(taille_px * 0.1)

        # Couleur du corps
        couleur_corps = (205, 124, 84)
        couleur_tete = (148, 192, 74)

        # Dessin du corps
        pygame.draw.circle(sprite, couleur_corps, (cx, cy), rayon_corps)
        pygame.draw.circle(sprite, couleur_tete, (cx, cy - 0.3* taille_px), rayon_tete)


        return sprite

    
    def dessiner(self, surface: pygame.Surface, herbivore: HerbivoreSysteme) -> None:
        """
        Dessine tous les herbivores vivants sur la surface donnée.
        """

        # Nombre total d'herbivores
        n = herbivore._nb
        if n == 0:
            return

        # Masque des herbivores vivants
        vivants = herbivore.vivant[:n]

        # Indices des herbivores vivants
        indices = np.where(vivants)[0]
        if len(indices) == 0:
            return

        # Positions et énergie
        x_arr = herbivore.x[indices]
        y_arr = herbivore.y[indices]
        energie_arr = herbivore.energie[indices]

        # Normalisation de l'énergie entre 0 et 1
        energie_norm = np.clip(energie_arr / 400, 0.0, 1.0)

        # Conversion énergie → index de taille
        taille_indices = (energie_norm * (self.nb_tailles - 1)).astype(np.int32)

        # Dessin
        for i in range(len(indices)):
            sprite: pygame.Surface  = self.sprites[taille_indices[i]]

            # Position en pixels (grille → écran)
            px = int(x_arr[i] * self.cell_size)
            py = int(y_arr[i] * self.cell_size)

            # Centrage du sprite dans la cellule
            offset = (self.cell_size - sprite.get_width()) // 2

            surface.blit(sprite, (px + offset, py + offset))


class FakeHerbivoreSysteme:
    def __init__(self):
        self._nb = 5

        self.vivant = np.array([True, True, True, True, True])

        self.x = np.array([2, 4, 6, 8, 10])
        self.y = np.array([5, 5, 5, 5, 5])

        # Différentes énergies pour tester les tailles
        self.energie = np.array([200, 260, 300, 350, 400])