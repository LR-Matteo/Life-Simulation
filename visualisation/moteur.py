# visualisation/moteur.py (VERSION 2)
"""Moteur de visualisation - Version 2 : Monde + Météo."""

import pygame
import numpy as np
from config.parametres import ParamsSimulation, ParamsMeteo, ParamsPlante, ParamsHerbivore
from core.enums import BiomeIdx
from core.temps import GestionnaireTemps
from systemes.monde import MondeSysteme
from systemes.meteo import MeteoSysteme
from visualisation.rendu_monde import RenduMonde
from visualisation.rendu_plante import RenduPlante
from visualisation.rendu_herbivore import RenduHerbivore
from systemes.plante import PlanteSysteme
from systemes.herbivore import HerbivoreSysteme
from stats.collecteur import CollecteurStats


class VisualisationPygame:
    """Affiche le monde avec météo dynamique."""
    
    def __init__(self, params: ParamsSimulation, params_meteo: ParamsMeteo, params_plantes: ParamsPlante,
                 params_herbivores: ParamsHerbivore,
                 cell_size: int = 16, capacite_plante: int = 10000, capacite_herbivore: int = 1000):
        self.params = params
        self.cell_size = cell_size
        
        # Générateur aléatoire
        self.rng = np.random.default_rng(params.seed)
        
        # Systèmes
        self.monde = MondeSysteme(params.largeur, params.hauteur, self.rng)
        self.meteo = MeteoSysteme(params_meteo.sigma, self.rng)
        self.temps = GestionnaireTemps()
        self.plante = PlanteSysteme(params_plantes, capacite=capacite_plante, rng=self.rng)
        self.herbivore = HerbivoreSysteme(params_herbivores, capacite_herbivore, self.rng)
        self.collecteur = CollecteurStats()
        # Dimensions
        self.screen_width = params.largeur * cell_size + 220  # +220 pour UI
        self.screen_height = params.hauteur * cell_size
        
        # Pygame
        pygame.init()
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("🌤️ Life Simulation - V2 Météo")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 22)
        
        # Renderer
        self.rendu_monde = None
        
        # État
        self.running = True
        self.paused = False
    
    def initialiser_biomes(self, biomes: list[BiomeIdx], strategie: str = 'vertical') -> None:
        """Génère les biomes."""
        if strategie == 'vertical':
            self.monde.generer_biomes_bandes_verticales(biomes)
        else:
            self.monde.generer_biomes_bandes_horizontales(biomes)
        
        self.rendu_monde = RenduMonde(self.monde, self.cell_size)
        self.plante.initialiser(self.monde, 10)
        self.rendu_plante = RenduPlante(self.cell_size)
        self.herbivore.initialiser(self.monde, 5)
        self.rendu_herbivore = RenduHerbivore(self.cell_size)
    
    def run(self, fps: int = 30) -> None:
        """Boucle principale."""
        while self.running:
            self._gerer_evenements()
            
            if not self.paused:
                self._update()
            
            self._dessiner()
            self.clock.tick(fps)
        
        pygame.quit()
    
    def _update(self) -> None:
        """Met à jour la simulation."""
        # Collecter les statistiques 
        self.collecteur.collecter(self.plante.nb_vivantes_biomes, self.plante.r_soleil_moy_biomes())
        evenements = self.temps.avancer_tick()

        # Upgrade Plante
        s, p= self.meteo.get_soleil(), self.meteo.get_pluie()
        self.plante.maj_energie(soleil=s, pluie=p, monde=self.monde)
        
        # Météo à chaque tick
        self.meteo.maj_tick(self.temps.saison)
        
        # Vent une fois par jour
        if evenements['nouveau_jour']:
            self.plante.reproduire(monde=self.monde, vent=self.meteo.get_vent())
            self.meteo.maj_vent()
        
        # Mettre à jour les couleurs du monde
        if self.rendu_monde:
            self.rendu_monde.maj_couleurs_meteo(self.meteo)
    
    def _gerer_evenements(self) -> None:
        """Gère les événements."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_SPACE:
                    self.paused = not self.paused
    
    def _dessiner(self) -> None:
        """Dessine la scène."""
        self.screen.fill((20, 20, 30))
        
        if self.rendu_monde:
            self.rendu_monde.dessiner(self.screen)
        
        self.rendu_plante.dessiner(self.screen, self.plante)
        self.rendu_herbivore.dessiner(self.screen, self.herbivore)
        
        self._dessiner_ui()
        pygame.display.flip()
    
    def _dessiner_ui(self) -> None:
        """Affiche les informations."""
        x_ui = self.params.largeur * self.cell_size + 10
        y = 10
        
        # Fond
        bg = pygame.Surface((200, self.screen_height - 20), pygame.SRCALPHA)
        bg.fill((0, 0, 0, 180))
        self.screen.blit(bg, (x_ui, y))
        
        # Temps
        info = self.temps.get_info()
        lignes = [
            f"Année {info['annee'] + 1}",
            f"{info['saison'].nom}",
            f"Jour {info['jour'] + 1}",
            f"Tick {info['tick']}",
            f"Plantes vivantes : {self.plante.nb_vivantes}"
            ""]
        
        for biome in BiomeIdx:       
            lignes.append("")
            lignes.append("ESPACE: Pause" if not self.paused else "⏸ EN PAUSE")
            lignes.append("ESC: Quitter")
            
            for i, texte in enumerate(lignes):
                surface = self.font.render(texte, True, (220, 220, 220))
                self.screen.blit(surface, (x_ui + 10, y + 10 + i * 20))