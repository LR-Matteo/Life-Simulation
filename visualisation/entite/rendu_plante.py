# ==============================================================================
# CLASSE DE RENDU POUR LES PLANTES
# ==============================================================================

from visualisation.entite.entite_general import RenduEntite
from entite_bio.plante import Plante
import pygame
from typing import Tuple

class RenduPlante(RenduEntite):
    """
    Gère le rendu visuel des plantes.
    
    Chaque plante est dessinée avec :
    - Une tige verticale verte
    - Des feuilles latérales (si l'énergie est suffisante)
    - Une tête colorée selon la résistance soleil/pluie
    - Un effet de brillance pour le relief
    
    La taille de la plante est proportionnelle à son énergie.
    La couleur de la tête varie du bleu (résistance pluie) au jaune (résistance soleil).
    
    Attributes:
        cell_size (int): Hérité de RenduEntite
        couleur_tige (tuple): Couleur RGB de la tige (vert forêt)
        energie_min_feuilles (float): Énergie minimum pour afficher les feuilles
    """
    
    def __init__(self, cell_size: int):
        """
        Initialise le renderer de plantes.
        
        Args:
            cell_size: Taille d'une cellule en pixels
        """
        # Appel du constructeur parent
        super().__init__(cell_size)
        
        # Couleur de la tige - vert forêt foncé
        # (34, 139, 34) = "Forest Green" en couleurs web
        self.couleur_tige = (34, 139, 34)
        
        # Seuil d'énergie pour afficher les feuilles
        # Les plantes faibles n'ont pas de feuilles
        self.energie_min_feuilles = 50
    
    def dessiner(self, surface: pygame.Surface, plante: Plante) -> None:
        """
        Dessine une plante complète sur la surface.
        
        L'ordre de dessin est important (du fond vers l'avant) :
        1. Tige
        2. Feuilles
        3. Tête (fleur/feuillage)
        4. Effet de brillance
        
        Args:
            surface: Surface Pygame sur laquelle dessiner
            plante: Instance de Plante à dessiner
        """
        # Calculer la position centrale de la cellule en pixels
        # plante.coord contient (x, y) en coordonnées de grille
        cx, cy = self._calculer_centre_cellule(plante.coord[0], plante.coord[1])
        
        # Calculer les dimensions basées sur l'énergie
        taille, hauteur_tige, rayon_tete = self._calculer_dimensions(plante.energie_actuelle)
        
        # Récupérer la couleur de la plante selon sa résistance
        couleur_tete = plante.get_color()
        
        # Calculer les positions verticales
        # La base est légèrement en dessous du centre (effet d'ancrage au sol)
        base_y = cy + self.cell_size // 3
        sommet_y = base_y - hauteur_tige
        
        # === DESSIN DE LA TIGE ===
        self._dessiner_tige(surface, cx, base_y, sommet_y)
        
        # === DESSIN DES FEUILLES (si assez d'énergie) ===
        if plante.energie_actuelle > self.energie_min_feuilles:
            feuille_y = base_y - hauteur_tige // 2
            self._dessiner_feuilles(surface, cx, feuille_y)
        
        # === DESSIN DE LA TÊTE ===
        self._dessiner_tete(surface, cx, sommet_y, rayon_tete, couleur_tete)
    
    def _calculer_centre_cellule(self, grid_x: int, grid_y: int) -> Tuple[int, int]:
        """
        Convertit des coordonnées de grille en coordonnées pixel centrées.
        
        Args:
            grid_x: Position X sur la grille (colonne)
            grid_y: Position Y sur la grille (ligne)
        
        Returns:
            Tuple (pixel_x, pixel_y) du centre de la cellule
        
        Example:
            Si cell_size = 16 et grid_x = 2, grid_y = 3 :
            pixel_x = 2 * 16 + 16/2 = 40
            pixel_y = 3 * 16 + 16/2 = 56
        """
        pixel_x = grid_x * self.cell_size + self.cell_size // 2
        pixel_y = grid_y * self.cell_size + self.cell_size // 2
        return (pixel_x, pixel_y)
    
    def _calculer_dimensions(self, energie: float) -> Tuple[float, int, int]:
        """
        Calcule les dimensions de la plante en fonction de son énergie.
        
        Une plante avec plus d'énergie est plus grande.
        
        Args:
            energie: Énergie actuelle de la plante (0 à 200 typiquement)
        
        Returns:
            Tuple (taille_relative, hauteur_tige_pixels, rayon_tete_pixels)
            
            - taille_relative: Facteur entre 0.3 (petite) et 0.8 (grande)
            - hauteur_tige: Hauteur de la tige en pixels
            - rayon_tete: Rayon du cercle de la tête en pixels
        """
        # Normaliser l'énergie entre 0 et 1, puis mapper vers [0.3, 0.8]
        # energie=0 → taille=0.3, energie=200 → taille=0.8
        taille = 0.3 + (energie / 200) * 0.5
        
        # Calculer les dimensions en pixels
        hauteur_tige = int(self.cell_size * taille * 0.6)
        rayon_tete = int(self.cell_size * taille * 0.3)
        
        return (taille, hauteur_tige, rayon_tete)
    
    def _dessiner_tige(self, surface: pygame.Surface, 
                       x: int, base_y: int, sommet_y: int) -> None:
        """
        Dessine la tige verticale de la plante.
        
        Args:
            surface: Surface Pygame
            x: Position X horizontale (centre)
            base_y: Position Y du bas de la tige
            sommet_y: Position Y du haut de la tige
        """
        # pygame.draw.line(surface, couleur, point_depart, point_arrivee, epaisseur)
        pygame.draw.line(
            surface,              # Où dessiner
            self.couleur_tige,    # Couleur de la ligne
            (x, base_y),          # Point de départ (bas)
            (x, sommet_y),        # Point d'arrivée (haut)
            2                     # Épaisseur en pixels
        )
    
    def _dessiner_feuilles(self, surface: pygame.Surface, 
                           x: int, y: int) -> None:
        """
        Dessine les deux feuilles latérales sur la tige.
        
        Les feuilles sont des petits triangles de chaque côté de la tige.
        
        Args:
            surface: Surface Pygame
            x: Position X de la tige
            y: Position Y où attacher les feuilles
        """
        # Feuille gauche - triangle pointant vers la gauche
        # Les points sont définis dans le sens horaire
        points_gauche = [
            (x - 2, y),        # Point d'attache sur la tige
            (x - 6, y - 3),    # Extrémité de la feuille
            (x - 2, y - 2)     # Retour vers la tige
        ]
        pygame.draw.polygon(surface, self.couleur_tige, points_gauche)
        
        # Feuille droite - miroir de la gauche
        points_droite = [
            (x + 2, y),
            (x + 6, y - 3),
            (x + 2, y - 2)
        ]
        pygame.draw.polygon(surface, self.couleur_tige, points_droite)
    
    def _dessiner_tete(self, surface: pygame.Surface,
                       x: int, y: int, rayon: int,
                       couleur: Tuple[int, int, int]) -> None:
        """
        Dessine la tête de la plante (fleur/feuillage).
        
        La tête est composée de :
        - Un cercle plein coloré
        - Un contour plus foncé
        - Un reflet (petit cercle clair) pour l'effet 3D
        
        Args:
            surface: Surface Pygame
            x: Position X du centre
            y: Position Y du centre
            rayon: Rayon du cercle en pixels
            couleur: Couleur RGB de la tête
        """
        # 1. Cercle principal (fond)
        # pygame.draw.circle(surface, couleur, centre, rayon)
        pygame.draw.circle(surface, couleur, (x, y), rayon)
        
        # 2. Contour plus foncé pour définir la forme
        couleur_contour = self._assombrir_couleur(couleur)
        # Le dernier argument (1) = épaisseur du contour seulement
        pygame.draw.circle(surface, couleur_contour, (x, y), rayon, 1)
        
        # 3. Effet de brillance (si la tête est assez grande)
        if rayon > 3:
            # Position du reflet : en haut à gauche du centre
            reflet_x = x - rayon // 3
            reflet_y = y - rayon // 3
            reflet_rayon = rayon // 4
            
            couleur_reflet = self._eclaircir_couleur(couleur)
            pygame.draw.circle(surface, couleur_reflet, 
                             (reflet_x, reflet_y), reflet_rayon)
            

if __name__ == "__main__":
    pygame.init()

    # -------------------------------
    # Fenêtre
    # -------------------------------
    LARGEUR, HAUTEUR = 800, 600
    screen = pygame.display.set_mode((LARGEUR, HAUTEUR))
    pygame.display.set_caption("Test rendu Plante")

    clock = pygame.time.Clock()

    # -------------------------------
    # Plante de test (mock)
    # -------------------------------
    class PlanteTest:
        def __init__(self, coord, energie, resistance_soleil):
            self.coord = coord  # (x, y) sur la grille
            self.energie_actuelle = energie
            self.resistance_soleil = resistance_soleil  # 0 → pluie, 1 → soleil

        def get_color(self):
            """
            Interpolation simple :
            bleu (pluie) → jaune (soleil)
            """
            bleu = (50, 100, 255)
            jaune = (255, 220, 50)

            t = self.resistance_soleil
            r = int(bleu[0] * (1 - t) + jaune[0] * t)
            g = int(bleu[1] * (1 - t) + jaune[1] * t)
            b = int(bleu[2] * (1 - t) + jaune[2] * t)

            return (r, g, b)

    # -------------------------------
    # Renderer
    # -------------------------------
    cell_size = 40
    rendu = RenduPlante(cell_size)

    # -------------------------------
    # Plantes de test
    # -------------------------------
    plantes = [
        PlanteTest((5, 8), 30, 0.0),   # petite, bleutée
        PlanteTest((8, 8), 80, 0.5),   # moyenne, verte/jaune
        PlanteTest((11, 8), 160, 1.0)  # grande, jaune
    ]

    # -------------------------------
    # Boucle principale
    # -------------------------------
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Animation légère : l’énergie oscille
        for plante in plantes:
            plante.energie_actuelle += 0.2
            if plante.energie_actuelle > 200:
                plante.energie_actuelle = 20

        # Fond
        screen.fill((200, 220, 200))  # vert clair "prairie"

        # Dessin des plantes
        for plante in plantes:
            rendu.dessiner(screen, plante)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
