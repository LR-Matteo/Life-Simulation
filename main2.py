"""
================================================================================
SYSTÈME DE RENDU POUR LA SIMULATION D'ÉVOLUTION
================================================================================

Ce module fournit les classes nécessaires pour visualiser le monde de simulation
avec Pygame. L'architecture est modulaire : chaque type d'entité (plante, 
herbivore) a sa propre classe de rendu.

Installation requise :
    pip install pygame

Structure du module :
    - RenduPlante : Gère le dessin des plantes
    - RenduHerbivore : Gère le dessin des herbivores
    - RenduMonde : Gère le dessin du monde (biomes, grille)
    - VisualisationMonde : Classe principale qui orchestre tout

Utilisation :
    python visualisation_monde.py

Auteur : [Ton nom]
Date : 2024
"""

import pygame
import math
import random
from dataclasses import dataclass
from typing import List


# Import de tes classes existantes
from visualisation.entite.rendu_monde import RenduMonde
from visualisation.entite.rendu_plante import RenduPlante
from visualisation.entite.rendu_herbivore import RenduHerbivore
from monde.biome import Biome
from entite_bio.plante import Plante
from entite_bio.herbivore import Herbivore

# ==============================================================================
# CONFIGURATION GLOBALE
# ==============================================================================

# Taille d'une cellule de la grille en pixels
# Plus cette valeur est grande, plus les entités seront grandes et détaillées
CELL_SIZE = 16

# Dimensions de la grille (en nombre de cellules, pas en pixels)
GRID_WIDTH = 40   # Nombre de colonnes
GRID_HEIGHT = 30  # Nombre de lignes

# Images par seconde - contrôle la fluidité de l'animation
# 30 FPS est un bon compromis entre fluidité et performance
FPS = 30


# ==============================================================================
# CLASSE PRINCIPALE DE VISUALISATION
# ==============================================================================

class VisualisationMonde:
    """
    Classe principale qui orchestre l'affichage de la simulation.
    
    Cette classe :
    - Initialise Pygame et crée la fenêtre
    - Gère la boucle principale (événements, mise à jour, rendu)
    - Coordonne les différents renderers (monde, plantes, herbivores)
    
    Architecture :
        VisualisationMonde
        ├── RenduMonde (biomes)
        ├── RenduPlante (plantes)
        └── RenduHerbivore (herbivores)
    
    Attributes:
        largeur, hauteur (int): Dimensions de la grille
        cell_size (int): Taille d'une cellule
        screen (Surface): Surface d'affichage Pygame
        clock (Clock): Horloge pour gérer le FPS
        
        rendu_monde (RenduMonde): Renderer pour les biomes
        rendu_plante (RenduPlante): Renderer pour les plantes
        rendu_herbivore (RenduHerbivore): Renderer pour les herbivores
        
        grille_biomes (list): Matrice des biomes
        plantes (list): Liste des plantes
        herbivores (list): Liste des herbivores
        
        running (bool): Flag pour la boucle principale
        paused (bool): Flag pour mettre en pause
        tick (int): Compteur de frames
    """
    
    def __init__(self, largeur: int, hauteur: int, cell_size: int = CELL_SIZE):
        """
        Initialise la visualisation.
        
        Args:
            largeur: Nombre de colonnes
            hauteur: Nombre de lignes
            cell_size: Taille d'une cellule en pixels
        """
        # Stocker les dimensions
        self.largeur = largeur
        self.hauteur = hauteur
        self.cell_size = cell_size
        
        # Calculer les dimensions en pixels
        self.screen_width = largeur * cell_size
        self.screen_height = hauteur * cell_size
        
        # === INITIALISATION PYGAME ===
        
        # pygame.init() initialise tous les modules Pygame
        pygame.init()
        
        # Créer la fenêtre d'affichage
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        
        # Définir le titre de la fenêtre
        pygame.display.set_caption("🌱 Simulation Évolution")
        
        # Créer une horloge pour contrôler le FPS
        self.clock = pygame.time.Clock()
        
        # Charger une police pour le texte
        # None = police par défaut, 24 = taille
        self.font = pygame.font.Font(None, 24)
        
        # === CRÉER LES RENDERERS ===
        
        self.rendu_monde = RenduMonde(largeur, hauteur, cell_size)
        self.rendu_plante = RenduPlante(cell_size)
        self.rendu_herbivore = RenduHerbivore(cell_size)
        
        # === DONNÉES DU MONDE ===
        
        self.grille_biomes: List[List[Biome]] = []
        self.plantes: List[Plante] = []
        self.herbivores: List[Herbivore] = []
        
        # === ÉTAT DE LA SIMULATION ===
        
        self.running = True    # La simulation tourne
        self.paused = False    # Pas en pause
        self.tick = 0          # Compteur de frames
    
    # =========================================================================
    # MÉTHODES D'INITIALISATION DU MONDE
    # =========================================================================
    
    def generer_biomes(self, biomes: List[Biome], strategie: str = 'bandes_verticales') -> None:
        """
        Génère la grille des biomes et crée le cache de rendu.
        
        Args:
            biomes: Liste des biomes à utiliser (ex: [Biome.PLAINE, Biome.DESERT])
            strategie: Comment répartir les biomes
                - 'bandes_verticales': Colonnes de chaque biome
                - 'bandes_horizontales': Lignes de chaque biome
                - 'aleatoire': Répartition aléatoire
        """
        self.grille_biomes = []
        nb_biomes = len(biomes)
        
        # Générer la grille selon la stratégie
        for y in range(self.hauteur):
            ligne = []
            for x in range(self.largeur):
                if strategie == 'bandes_verticales':
                    # Diviser la largeur en bandes égales
                    idx = min(x // (self.largeur // nb_biomes), nb_biomes - 1)
                elif strategie == 'bandes_horizontales':
                    # Diviser la hauteur en bandes égales
                    idx = min(y // (self.hauteur // nb_biomes), nb_biomes - 1)
                else:
                    # Aléatoire
                    idx = random.randint(0, nb_biomes - 1)
                
                ligne.append(biomes[idx])
            self.grille_biomes.append(ligne)
        
        # Créer le cache de rendu pour les biomes
        self.rendu_monde.creer_cache(self.grille_biomes)
    
    def ajouter_plante(self, x: int, y: int, r_soleil: float = 1.0) -> None:
        """
        Ajoute une plante à la position donnée.
        
        Args:
            x: Colonne (0 à largeur-1)
            y: Ligne (0 à hauteur-1)
            r_soleil: Résistance au soleil (0 à 2, 1 = équilibre)
        """
        if 0 <= x < self.largeur and 0 <= y < self.hauteur:
            biome = self.grille_biomes[y][x]
            plante = Plante(
                coord=(x, y),
                resistance_soleil=r_soleil,
                biome=biome
            )
            self.plantes.append(plante)
    
    def ajouter_plantes_aleatoires(self, n: int) -> None:
        """
        Ajoute n plantes à des positions aléatoires.
        
        Args:
            n: Nombre de plantes à ajouter
        """
        # Créer une liste de toutes les positions possibles
        positions = [(x, y) for x in range(self.largeur) for y in range(self.hauteur)]
        
        # Mélanger aléatoirement
        random.shuffle(positions)
        
        # Ajouter les plantes
        for i in range(min(n, len(positions))):
            x, y = positions[i]
            r_soleil = random.uniform(0.3, 1.7)
            self.ajouter_plante(x, y, r_soleil)
    
    def ajouter_herbivore(self, x: float, y: float) -> None:
        """
        Ajoute un herbivore à la position donnée.
        
        Args:
            x: Position X en pixels
            y: Position Y en pixels
        """
        herbivore = Herbivore(
            x=x,
            y=y,
            direction=random.uniform(0, 2 * math.pi),
            energie=100
        )
        self.herbivores.append(herbivore)
    
    # =========================================================================
    # MÉTHODES DE DESSIN
    # =========================================================================
    
    def dessiner(self) -> None:
        """
        Dessine l'ensemble de la scène.
        
        Ordre de rendu (du fond vers l'avant) :
        1. Biomes (arrière-plan)
        2. Plantes
        3. Herbivores
        4. Interface utilisateur (par-dessus tout)
        """
        # 1. Dessiner les biomes
        self.rendu_monde.dessiner(self.screen)
        
        # 2. Dessiner chaque plante
        for plante in self.plantes:
            self.rendu_plante.dessiner(self.screen, plante)
        
        # 3. Dessiner chaque herbivore
        for herbivore in self.herbivores:
            self.rendu_herbivore.dessiner(self.screen, herbivore)
        
        # 4. Dessiner l'UI
        self._dessiner_ui()
        
        # 5. Mettre à jour l'affichage
        # flip() affiche tout ce qui a été dessiné
        pygame.display.flip()
    
    def _dessiner_ui(self) -> None:
        """
        Dessine l'interface utilisateur (statistiques, contrôles).
        """
        # Créer une surface semi-transparente pour le fond du texte
        # SRCALPHA permet la transparence
        ui_surface = pygame.Surface((200, 100), pygame.SRCALPHA)
        ui_surface.fill((0, 0, 0, 150))  # Noir avec alpha=150 (semi-transparent)
        self.screen.blit(ui_surface, (10, 10))
        
        # Préparer les textes à afficher
        textes = [
            f"Tick: {self.tick}",
            f"Plantes: {len(self.plantes)}",
            f"Herbivores: {len(self.herbivores)}",
            f"{'⏸ PAUSE' if self.paused else '▶ EN COURS'}",
            "Espace: Pause | R: Reset"
        ]
        
        # Dessiner chaque ligne de texte
        for i, texte in enumerate(textes):
            # render(texte, antialiasing, couleur)
            surface_texte = self.font.render(texte, True, (255, 255, 255))
            self.screen.blit(surface_texte, (15, 15 + i * 18))
    
    # =========================================================================
    # BOUCLE PRINCIPALE
    # =========================================================================
    
    def gerer_evenements(self) -> None:
        """
        Gère les événements clavier et souris.
        
        Événements gérés :
        - Fermeture de la fenêtre
        - Touches clavier (Espace, R, Échap)
        - Clic souris
        """
        for event in pygame.event.get():
            # Fermeture de la fenêtre (clic sur la croix)
            if event.type == pygame.QUIT:
                self.running = False
            
            # Appui sur une touche
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                elif event.key == pygame.K_r:
                    self.reset()
            
            # Clic souris
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Clic gauche
                    # Convertir position pixel → position grille
                    mx, my = pygame.mouse.get_pos()
                    gx = mx // self.cell_size
                    gy = my // self.cell_size
                    self.ajouter_plante(gx, gy, random.uniform(0.3, 1.7))
    
    def update(self) -> None:
        """
        Met à jour la logique de simulation.
        
        Cette méthode est appelée à chaque frame si pas en pause.
        C'est ici que tu connecteras ta vraie logique de simulation.
        """
        if self.paused:
            return
        
        self.tick += 1
        
        # === LOGIQUE DE DÉMONSTRATION ===
        # À remplacer par ta vraie simulation
        
        # Faire varier l'énergie des plantes
        for plante in self.plantes:
            plante.energie_actuelle += random.uniform(-2, 2)
            plante.energie_actuelle = max(10, min(200, plante.energie_actuelle))
            plante.age += 1
        
        # Déplacer les herbivores
        for herbivore in self.herbivores:
            # Changer légèrement la direction (mouvement brownien)
            herbivore.direction += random.uniform(-0.2, 0.2)
            
            # Avancer dans la direction
            herbivore.x += math.cos(herbivore.direction) * herbivore.vitesse
            herbivore.y += math.sin(herbivore.direction) * herbivore.vitesse
            
            # Rebondir sur les bords
            if herbivore.x < 0 or herbivore.x >= self.screen_width:
                herbivore.direction = math.pi - herbivore.direction
                herbivore.x = max(0, min(self.screen_width - 1, herbivore.x))
            if herbivore.y < 0 or herbivore.y >= self.screen_height:
                herbivore.direction = -herbivore.direction
                herbivore.y = max(0, min(self.screen_height - 1, herbivore.y))
    
    def reset(self) -> None:
        """
        Réinitialise la simulation.
        """
        self.plantes.clear()
        self.herbivores.clear()
        self.tick = 0
        self.ajouter_plantes_aleatoires(50)
    
    def run(self) -> None:
        """
        Lance la boucle principale.
        
        La boucle :
        1. Gère les événements (clavier, souris)
        2. Met à jour la logique
        3. Dessine la scène
        4. Attend pour respecter le FPS
        """
        while self.running:
            self.gerer_evenements()
            self.update()
            self.dessiner()
            
            # tick(FPS) attend le temps nécessaire pour respecter le FPS
            self.clock.tick(FPS)
        
        # Nettoyer Pygame proprement
        pygame.quit()


# ==============================================================================
# POINT D'ENTRÉE
# ==============================================================================

def main():
    """
    Fonction principale pour lancer la démonstration.
    """
    print("=" * 60)
    print("🌱 SIMULATION D'ÉVOLUTION - Maquette de Visualisation")
    print("=" * 60)
    print()
    print("Contrôles :")
    print("  - Espace     : Pause / Reprendre")
    print("  - Clic gauche: Ajouter une plante")
    print("  - R          : Réinitialiser")
    print("  - Échap      : Quitter")
    print()
    
    # Créer la visualisation
    monde = VisualisationMonde(
        largeur=GRID_WIDTH,
        hauteur=GRID_HEIGHT,
        cell_size=CELL_SIZE
    )
    
    # Générer les biomes
    monde.generer_biomes(
        biomes=[Biome.PLAINE, Biome.DESERT, Biome.MARAIS],
        strategie='bandes_verticales'
    )
    
    # Ajouter des entités initiales
    monde.ajouter_plantes_aleatoires(50)
    
    for _ in range(5):
        monde.ajouter_herbivore(
            x=random.uniform(50, monde.screen_width - 50),
            y=random.uniform(50, monde.screen_height - 50)
        )
    
    # Lancer la simulation
    monde.run()


if __name__ == '__main__':
    main()