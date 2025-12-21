"""Système météorologique vectorisé."""

import numpy as np
from config.constantes import NB_BIOMES, NB_METEO
from config.references import METEO_REFERENCE
from core.enums import SaisonIdx, MeteoIdx

class MeteoSysteme:
    """Gère la météo de tous les biomes avec NumPy."""
    
    def __init__(self, sigma: float, rng: np.random.Generator):
        self.sigma = sigma
        self.rng = rng
        
        # État actuel : (NB_BIOMES, NB_METEO)
        self.etat_actuel = METEO_REFERENCE[:, SaisonIdx.PRINTEMPS, :].copy()
        
        # Vent par biome : (NB_BIOMES,)
        self.vent = rng.uniform(0, 1, size=NB_BIOMES).astype(np.float32)
    
    def maj_tick(self, saison: SaisonIdx) -> None:
        """Met à jour la météo pour un tick."""
        # Valeurs de référence
        reference = METEO_REFERENCE[:, saison, :]
        
        # Bruit gaussien
        bruit = self.rng.normal(0, self.sigma, size=(NB_BIOMES, NB_METEO))
        
        # Appliquer
        nouvel_etat = reference + bruit
        nouvel_etat = np.maximum(nouvel_etat, 0.01)
        
        # Normaliser (somme = 1)
        sommes = nouvel_etat.sum(axis=1, keepdims=True)
        self.etat_actuel = (nouvel_etat / sommes).astype(np.float32)

    def get_meteo_pour_plantes(self, biomes_plantes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """
        Retourne soleil et pluie pour chaque plante selon son biome.
        
        Args:
            biomes_plantes: Array (N,) des index de biome de chaque plante
            
        Returns:
            Tuple (soleil, pluie) où chaque élément est un array (N,)
        """
        soleil = self.etat_actuel[biomes_plantes, MeteoIdx.SOLEIL]
        pluie = self.etat_actuel[biomes_plantes, MeteoIdx.PLUIE]
        return soleil, pluie
    
    def maj_vent(self) -> None:
        """Met à jour le vent (appelé une fois par jour)."""
        delta = self.rng.normal(0, 0.1, size=NB_BIOMES)
        self.vent = np.clip(self.vent + delta, 0.0, 1.0).astype(np.float32)
    
    def get_soleil(self) -> np.ndarray:
        """Retourne le soleil pour tous les biomes."""
        return self.etat_actuel[:, MeteoIdx.SOLEIL]
    
    def get_nuage(self) -> np.ndarray:
        """Retourne le nuage pour tous les biomes."""
        return self.etat_actuel[:, MeteoIdx.NUAGE]
    
    def get_pluie(self) -> np.ndarray:
        """Retourne la pluie pour tous les biomes."""
        return self.etat_actuel[:, MeteoIdx.PLUIE]
    
    def get_vent(self) -> np.ndarray:
        """Retourne le vent pour tous les biomes."""
        return self.vent