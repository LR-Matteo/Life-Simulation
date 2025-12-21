"""Dataclasses de configuration."""

from dataclasses import dataclass

@dataclass
class ParamsSimulation:
    """Paramètres généraux de la simulation."""
    largeur: int = 50
    hauteur: int = 40
    seed: int | None = None

@dataclass
class ParamsMeteo:
    """Paramètres du système météo."""
    sigma: float = 0.01  # Écart-type du bruit

@dataclass
class ParamsPlante:
    """Paramètres des plantes."""
    k_graine: float = 5
    k_vent: float = 3
    p_mutation: float = 0.5
    sigma_mutation: float = 0.05
    duree_vie: int = 5*24
    energie_max: int = 200
    capacite: int = 10000
    gain_max: float = 0.25
    alpha: float = 0.125

@dataclass
class ParamsHerbivore:
    """Paramètres des herbivores"""
    vue: float = 3
    vitesse: float = 5
    p_mutation: float = 0.5
    sigma_mutation: float = 0.1
    cout_biologique_vitesse: float = 5
    cout_biologique_vue: float = 5
    energie_init: int = 200

