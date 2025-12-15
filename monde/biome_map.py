from monde.map import Map
from environnement.config_globale import GestionnaireMeteo
from monde.biome import Biome


class MapBiome(Map):
    def __init__(self, map, biome: Biome):
        super().__init__(map)
        self.biome = biome
        self.gestionnaire_meteo = GestionnaireMeteo(biome)

