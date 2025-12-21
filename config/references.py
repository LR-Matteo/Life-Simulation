"""Valeurs de référence pour la météo."""

import numpy as np

# Shape: (NB_BIOMES, NB_SAISONS, NB_METEO)
# [biome][saison][soleil, nuage, pluie]
METEO_REFERENCE = np.array([
    # PLAINE
    [
        [0.50, 0.30, 0.20],  # Printemps
        [0.70, 0.20, 0.10],  # Été
        [0.30, 0.40, 0.30],  # Automne
        [0.40, 0.40, 0.20],  # Hiver
    ],
    # DESERT
    [
        [0.80, 0.15, 0.05],  # Printemps
        [0.90, 0.08, 0.02],  # Été
        [0.75, 0.20, 0.05],  # Automne
        [0.7, 0.25, 0.05],  # Hiver
    ],
    # MARAIS
    [
        [0.05, 0.20, 0.75],  # Printemps
        [0.10, 0.20, 0.70],  # Été
        [0.02, 0.8, 0.90],  # Automne
        [0.10, 0.10, 0.80],  # Hiver
    ],
], dtype=np.float32)