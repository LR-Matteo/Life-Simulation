from visualisation.entite.entite_general import RenduEntite
from entite_bio.herbivore import Herbivore
import pygame
import math


# ==============================================================================
# CLASSE DE RENDU POUR LES HERBIVORES
# ==============================================================================

class RenduHerbivore(RenduEntite):
    """
    Gère le rendu visuel des herbivores.
    
    Chaque herbivore est dessiné avec :
    - Un corps ovale/cercle
    - Une tête orientée dans la direction du mouvement
    - Un œil pour indiquer la direction
    - Optionnellement : des pattes, une queue, etc.
    
    La taille de l'herbivore est proportionnelle à son énergie.
    
    Attributes:
        cell_size (int): Hérité de RenduEntite
        couleur_corps (tuple): Couleur RGB du corps
        couleur_oeil (tuple): Couleur RGB de l'œil
        taille_base (int): Taille minimum en pixels
        taille_bonus (int): Taille supplémentaire à pleine énergie
    """
    
    def __init__(self, cell_size: int):
        """
        Initialise le renderer d'herbivores.
        
        Args:
            cell_size: Taille d'une cellule en pixels
        """
        super().__init__(cell_size)
        
        # Couleurs de l'herbivore
        self.couleur_corps = (139, 90, 43)   # Brun "saddle brown"
        self.couleur_oeil = (0, 0, 0)        # Noir
        self.couleur_contour = (90, 60, 30)  # Brun foncé
        
        # Paramètres de taille
        self.taille_base = 8      # Taille minimum (énergie = 0)
        self.taille_bonus = 6     # Taille ajoutée à pleine énergie
    
    def dessiner(self, surface: pygame.Surface, herbivore: Herbivore) -> None:
        """
        Dessine un herbivore complet sur la surface.
        
        L'ordre de dessin (du fond vers l'avant) :
        1. Corps principal
        2. Tête
        3. Œil
        
        Args:
            surface: Surface Pygame sur laquelle dessiner
            herbivore: Instance d'Herbivore à dessiner
        """
        # Récupérer position et direction
        x, y = herbivore.x, herbivore.y
        direction = herbivore.direction
        
        # Calculer la taille selon l'énergie
        taille = self._calculer_taille(herbivore.energie)
        
        # Dessiner les différentes parties
        self._dessiner_corps(surface, x, y, taille)
        self._dessiner_tete(surface, x, y, direction, taille)
        self._dessiner_oeil(surface, x, y, direction, taille)
    
    def _calculer_taille(self, energie: float) -> float:
        """
        Calcule la taille de l'herbivore selon son énergie.
        
        Args:
            energie: Énergie actuelle (0 à 100 typiquement)
        
        Returns:
            Taille en pixels (rayon du corps)
        """
        # Normaliser l'énergie et calculer la taille
        # energie=0 → taille_base, energie=100 → taille_base + taille_bonus
        return self.taille_base + (energie / 100) * self.taille_bonus
    
    def _dessiner_corps(self, surface: pygame.Surface,
                        x: float, y: float, taille: float) -> None:
        """
        Dessine le corps principal de l'herbivore.
        
        Pour l'instant c'est un simple cercle.
        Peut être amélioré avec une ellipse orientée selon la direction.
        
        Args:
            surface: Surface Pygame
            x, y: Position du centre en pixels
            taille: Rayon du corps
        """
        # Corps principal (cercle plein)
        pygame.draw.circle(
            surface, 
            self.couleur_corps, 
            (int(x), int(y)),  # Centre (doit être des entiers)
            int(taille)        # Rayon
        )
        
        # Contour pour mieux définir la forme
        pygame.draw.circle(
            surface,
            self.couleur_contour,
            (int(x), int(y)),
            int(taille),
            2  # Épaisseur du contour
        )
    
    def _dessiner_tete(self, surface: pygame.Surface,
                       x: float, y: float, 
                       direction: float, taille: float) -> None:
        """
        Dessine la tête de l'herbivore, orientée selon sa direction.
        
        La tête est placée devant le corps, dans la direction du mouvement.
        
        Args:
            surface: Surface Pygame
            x, y: Position du centre du corps
            direction: Angle en radians
            taille: Rayon du corps (la tête est proportionnelle)
        """
        # Calculer la position de la tête
        # cos(direction) = composante X, sin(direction) = composante Y
        tete_x = x + math.cos(direction) * taille
        tete_y = y + math.sin(direction) * taille
        
        # La tête est plus petite que le corps (50%)
        taille_tete = taille * 0.5
        
        # Dessiner la tête
        pygame.draw.circle(
            surface,
            self.couleur_corps,
            (int(tete_x), int(tete_y)),
            int(taille_tete)
        )
    
    def _dessiner_oeil(self, surface: pygame.Surface,
                       x: float, y: float,
                       direction: float, taille: float) -> None:
        """
        Dessine l'œil de l'herbivore.
        
        L'œil est placé sur la tête, légèrement vers l'avant.
        
        Args:
            surface: Surface Pygame
            x, y: Position du centre du corps
            direction: Angle en radians
            taille: Rayon du corps
        """
        # Position de la tête
        tete_x = x + math.cos(direction) * taille
        tete_y = y + math.sin(direction) * taille
        
        # L'œil est légèrement devant le centre de la tête
        oeil_offset = taille * 0.3
        oeil_x = tete_x + math.cos(direction) * oeil_offset
        oeil_y = tete_y + math.sin(direction) * oeil_offset
        
        # Dessiner l'œil (petit cercle noir)
        pygame.draw.circle(
            surface,
            self.couleur_oeil,
            (int(oeil_x), int(oeil_y)),
            2  # Rayon fixe de 2 pixels
        )



if __name__ == "__main__":
    pygame.init()

    # -------------------------------
    # Paramètres de la fenêtre
    # -------------------------------
    LARGEUR, HAUTEUR = 800, 600
    screen = pygame.display.set_mode((LARGEUR, HAUTEUR))
    pygame.display.set_caption("Test rendu Herbivore")

    clock = pygame.time.Clock()

    # -------------------------------
    # Herbivore de test (mock simple)
    # -------------------------------
    class HerbivoreTest:
        def __init__(self, x, y):
            self.x = x
            self.y = y
            self.direction = 0.0   # radians
            self.energie = 80.0    # entre 0 et 100

    herbivore = HerbivoreTest(LARGEUR // 2, HAUTEUR // 2)

    # Renderer
    rendu = RenduHerbivore(cell_size=32)

    # -------------------------------
    # Boucle principale
    # -------------------------------
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Mise à jour (rotation lente pour voir l’orientation)
        herbivore.direction += 0.02

        # Nettoyage écran
        screen.fill((220, 220, 220))  # fond gris clair

        # Dessin
        rendu.dessiner(screen, herbivore)

        # Affichage
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
