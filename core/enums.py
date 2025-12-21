"""Énumérations indexables pour NumPy."""

from enum import IntEnum

class BiomeIdx(IntEnum):
    PLAINE = 0
    DESERT = 1
    MARAIS = 2

class SaisonIdx(IntEnum):
    PRINTEMPS = 0
    ETE = 1
    AUTOMNE = 2
    HIVER = 3
    
    def suivante(self) -> 'SaisonIdx':
        """Retourne la saison suivante."""
        return SaisonIdx((self.value + 1) % 4)
    
    @property
    def nom(self) -> str:
        """Nom avec emoji."""
        noms = {0: "🌸 Printemps", 1: "☀️ Été", 2: "🍂 Automne", 3: "❄️ Hiver"}
        return noms[self.value]

class MeteoIdx(IntEnum):
    SOLEIL = 0
    NUAGE = 1
    PLUIE = 2