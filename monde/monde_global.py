from monde.cellule import Cellule
from monde.biome import Biome
from environnement.config_globale import GestionnaireMeteo
from entite_bio.gestionnaire_plante import GestionnairePlante
from environnement.saisons import Saison
import numpy as np
from enum import Enum
from typing import Callable
from dataclasses import dataclass
import random


class StrategyRepartition(Enum):
    """Stratégies de répartition des biomes."""
    BANDES_HORIZONTALES = "bandes_horizontales"
    BANDES_VERTICALES = "bandes_verticales"
    ZONES_CARREES = "zones_carrees"
    BRUIT = "bruit"
    UNIFORME = "uniforme" 


@dataclass
class ConfigGenerateur:
    """Configuration du générateur de monde."""
    biomes: list[Biome]                          # Biomes à utiliser
    strategie: StrategyRepartition               # Comment les répartir
    seed: int | None = None                      # Pour reproductibilité
    proportions: dict[Biome, float] | None = None  # Proportions personnalisées (optionnel)


class GenerateurMonde:
    """
    Génère un monde avec flexibilité sur les biomes et leur répartition.
    
    Exemples d'utilisation:
        # Monde avec un seul biome
        config = ConfigGenerateur(
            biomes=[Biome.PLAINE],
            strategie=StrategyRepartition.UNIFORME
        )
        
        # Monde avec deux biomes en bandes
        config = ConfigGenerateur(
            biomes=[Biome.DESERT, Biome.MARAIS],
            strategie=StrategyRepartition.BANDES_HORIZONTALES
        )
        
        # Monde complet avec bruit
        config = ConfigGenerateur(
            biomes=[Biome.PLAINE, Biome.DESERT, Biome.MARAIS],
            strategie=StrategyRepartition.BRUIT,
            seed=42
        )
    """
    
    def __init__(self, config: ConfigGenerateur):
        self.config = config
        self.biomes = config.biomes
        
        if config.seed is not None:
            np.random.seed(config.seed)
        
        # Proportions par défaut : équitables
        if config.proportions is None:
            n = len(self.biomes)
            self.proportions = {b: 1.0 / n for b in self.biomes}
        else:
            self.proportions = config.proportions
        
        # Mapping stratégie → fonction
        self._strategies: dict[StrategyRepartition, Callable] = {
            StrategyRepartition.BANDES_HORIZONTALES: self._biome_bandes_h,
            StrategyRepartition.BANDES_VERTICALES: self._biome_bandes_v,
            StrategyRepartition.ZONES_CARREES: self._biome_zones,
            StrategyRepartition.BRUIT: self._biome_bruit,
            StrategyRepartition.UNIFORME: self._biome_uniforme,
        }
    
    def generer(self, largeur: int, hauteur: int) -> dict[tuple[int, int], Cellule]:
        """Génère la grille du monde."""
        grille = {}
        
        for x in range(largeur):
            for y in range(hauteur):
                biome = self._determiner_biome(x, y, largeur, hauteur)
                grille[(x, y)] = Cellule(biome=biome)
        
        return grille
    
    def _determiner_biome(self, x: int, y: int, largeur: int, hauteur: int) -> Biome:
        """Délègue à la stratégie configurée."""
        strategy_fn = self._strategies[self.config.strategie]
        return strategy_fn(x, y, largeur, hauteur)
    
    # -------------------------------------------------------------------------
    # Stratégies de répartition
    # -------------------------------------------------------------------------
    
    def _biome_uniforme(self, x: int, y: int, largeur: int, hauteur: int) -> Biome:
        """Un seul biome partout."""
        return self.biomes[0]
    
    def _biome_bandes_h(self, x: int, y: int, largeur: int, hauteur: int) -> Biome:
        """Bandes horizontales (selon y)."""
        ratio = y / hauteur
        return self._biome_par_ratio(ratio)
    
    def _biome_bandes_v(self, x: int, y: int, largeur: int, hauteur: int) -> Biome:
        """Bandes verticales (selon x)."""
        ratio = x / largeur
        return self._biome_par_ratio(ratio)
    
    def _biome_zones(self, x: int, y: int, largeur: int, hauteur: int) -> Biome:
        """Zones carrées (grille)."""
        n = len(self.biomes)
        
        # Diviser en grille sqrt(n) x sqrt(n) ou 2x2, 1x2, etc.
        if n == 1:
            return self.biomes[0]
        elif n == 2:
            # Deux zones : gauche/droite
            return self.biomes[0] if x < largeur / 2 else self.biomes[1]
        else:
            # Quatre zones (2x2)
            col = 0 if x < largeur / 2 else 1
            row = 0 if y < hauteur / 2 else 1
            index = (row * 2 + col) % n
            return self.biomes[index]
    
    def _biome_bruit(self, x: int, y: int, largeur: int, hauteur: int) -> Biome:
        """Répartition par bruit (pseudo-aléatoire cohérent)."""
        valeur = self._bruit_simple(x, y, scale=0.08)
        return self._biome_par_ratio(valeur)
    
    def _biome_par_ratio(self, ratio: float) -> Biome:
        """
        Convertit un ratio [0, 1] en biome selon les proportions.
        Ex: 2 biomes à 50/50 → ratio < 0.5 = biome 1, sinon biome 2
        """
        cumul = 0.0
        
        for biome in self.biomes:
            cumul += self.proportions[biome]
            if ratio < cumul:
                return biome
        
        return self.biomes[-1]  # Fallback
    
    def _bruit_simple(self, x: int, y: int, scale: float) -> float:
        """Bruit pseudo-aléatoire simple pour créer des zones organiques."""
        val = (
            np.sin(x * scale * 1.5) * np.cos(y * scale) +
            np.sin((x + y) * scale * 0.7) * 0.5 +
            np.cos(x * scale * 0.5) * np.sin(y * scale * 1.2) * 0.3
        )
        return (val + 2) / 4  # Normaliser entre 0 et 1

from entite_bio.gestionnaire_plante import ParamPlante
from entite_bio.plante import Plante

class Monde:
    def __init__(self, largeur: int, hauteur: int, params_plantes: ParamPlante):
        self.largeur = largeur
        self.hauteur = hauteur
        self.grille: dict[tuple[int, int], Cellule] = {}
        self.gestionnaires_meteo: dict[Biome, GestionnaireMeteo] = {}
        self.gestionnaire_plantes: GestionnairePlante = GestionnairePlante()
        self.params_plantes = params_plantes
    
    def generer(self, generateur: GenerateurMonde, sigma: float, nb_plantes_init):
        """Génère le monde avec le générateur fourni."""
        self.grille = generateur.generer(self.largeur, self.hauteur)
        
        # Créer les gestionnaires météo pour les biomes présents
        biomes_presents = set(cellule.biome for cellule in self.grille.values())
        self.gestionnaires_meteo = {
            biome: GestionnaireMeteo(sigma=sigma, biome=biome) 
            for biome in biomes_presents
        }
        coords = random.sample(list(self.grille.keys()), nb_plantes_init)
        for coord in coords:
            self.gestionnaire_plantes.plantes.append(
                Plante(
                    resistance_soleil=self.params_plantes.r_soleil_init, 
                    resistance_pluie=self.params_plantes.r_pluie_init,
                    coord= coord, biome=self.get_cellule(coord[0], coord[1]).biome))
    
    def get_cellule(self, x: int, y: int) -> Cellule | None:
        return self.grille.get((x, y))
    
    def get_biome_at(self, x: int, y: int) -> Biome | None:
        cellule = self.get_cellule(x, y)
        return cellule.biome if cellule else None
    
    def get_meteo_at(self, x: int, y: int, saison: Saison):
        biome = self.get_biome_at(x, y)
        if biome is None:
            return None
        return self.gestionnaires_meteo[biome].etat_actuel.get(saison)
    
    def maj_meteo(self, saison: Saison):
        for gestionnaire in self.gestionnaires_meteo.values():
            gestionnaire.maj_meteo_par_tick(saison)
    
    def get_biomes_presents(self) -> set[Biome]:
        """Retourne les biomes présents dans ce monde."""
        return set(self.gestionnaires_meteo.keys())
    
    def get_statistiques(self) -> dict:
        """Retourne des stats sur le monde."""
        compteur = {biome: 0 for biome in Biome}
        
        for cellule in self.grille.values():
            compteur[cellule.biome] += 1
        
        total = len(self.grille)
        
        return {
            "dimensions": (self.largeur, self.hauteur),
            "total_cellules": total,
            "biomes": {
                biome.value: {
                    "count": count,
                    "pourcentage": round(count / total * 100, 1)
                }
                for biome, count in compteur.items()
                if count > 0
            }
        }