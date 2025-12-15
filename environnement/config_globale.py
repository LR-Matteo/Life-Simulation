from environnement.config_meteo import ConfigMeteo
from environnement.config_saison import ConfigSaison
from environnement.meteo import Meteo
from environnement.saisons import Saison
from monde.biome import Biome
from environnement.parametres import config_global
import random
import numpy as np

class GestionnaireMeteo:

    def __init__(
        self, 
        sigma: float = 0.005,  # sigma en premier avec valeur par défaut
        biome: Biome = Biome.PLAINE,
        config_initial: dict[Biome, ConfigSaison] = config_global,
        vent: float = 0.3
    ):
        self.vent = vent
        self.config_initial = config_initial.get(biome)
        self.sigma = sigma
        self.etat_actuel: dict[Saison, ConfigMeteo] = {}
        self.biome = biome

    def obtenir_probas_init(self, saison: Saison) -> dict:
        return self.config_initial.config_meteo_saison[saison].probabilites
    
    def obtenir_probas(self, saison: Saison) -> dict:
        if self.etat_actuel:
            return self.etat_actuel[saison].probabilites
        else:
            return self.config_initial.config_meteo_saison[saison].probabilites
       

    def maj_meteo_par_tick(self, saison: Saison):

        soleil = self.obtenir_probas_init(saison)[Meteo.SOLEIL]
        nuage = self.obtenir_probas_init(saison)[Meteo.NUAGE]
        pluie = self.obtenir_probas_init(saison)[Meteo.PLUIE]

        soleil += self.sigma * np.random.normal(0,1)
        nuage += self.sigma * np.random.normal(0,1)
        pluie += self.sigma * np.random.normal(0,1)

        if soleil < 0:
            soleil = 0
        if nuage < 0:
            nuage = 0
        if pluie < 0:
            nuage = 0

        soleil_normalise = soleil / (soleil+nuage+pluie)
        nuage_normalise = nuage / (soleil+nuage+pluie)
        pluie_normalise = pluie / (soleil+nuage+pluie)

        self.etat_actuel = {saison: ConfigMeteo(probabilites=
                                            {Meteo.SOLEIL: soleil_normalise,
                                             Meteo.NUAGE: nuage_normalise,
                                             Meteo.PLUIE: pluie_normalise}, vent=self.vent)}
        
    def maj_vent(self):
        self.vent = np.random.uniform(0,1)
        




            
