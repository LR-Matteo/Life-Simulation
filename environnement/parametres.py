from environnement.config_meteo import ConfigMeteo
from environnement.config_saison import ConfigSaison
from environnement.meteo import Meteo
from environnement.saisons import Saison
from monde.biome import Biome

vent = 0.3

config_saison_plaine = ConfigSaison(
    {Saison.PRINTEMPS: ConfigMeteo(probabilites={
        Meteo.SOLEIL: 0.5,
        Meteo.NUAGE: 0.3,
        Meteo.PLUIE: 0.2
    }, vent=vent),
    Saison.ETE: ConfigMeteo(probabilites={
        Meteo.SOLEIL: 0.7,
        Meteo.NUAGE: 0.2,
        Meteo.PLUIE: 0.1
    }, vent=vent),
    Saison.AUTOMNE: ConfigMeteo(probabilites={
        Meteo.SOLEIL: 0.3,
        Meteo.NUAGE: 0.4,
        Meteo.PLUIE: 0.3
    }, vent=vent),
    Saison.HIVER: ConfigMeteo(probabilites={
        Meteo.SOLEIL: 0.4,
        Meteo.NUAGE: 0.4,
        Meteo.PLUIE: 0.2
    }, vent=vent),
    }
)

config_saison_desert = ConfigSaison(
    {Saison.PRINTEMPS: ConfigMeteo(probabilites={
        Meteo.SOLEIL: 0.8,
        Meteo.NUAGE: 0.15,
        Meteo.PLUIE: 0.05
    }, vent=vent),
    Saison.ETE: ConfigMeteo(probabilites={
        Meteo.SOLEIL: 0.9,
        Meteo.NUAGE: 0.08,
        Meteo.PLUIE: 0.02
    }, vent=vent),
    Saison.AUTOMNE: ConfigMeteo(probabilites={
        Meteo.SOLEIL: 0.75,
        Meteo.NUAGE: 0.2,
        Meteo.PLUIE: 0.05
    }, vent=vent),
    Saison.HIVER: ConfigMeteo(probabilites={
        Meteo.SOLEIL: 0.7,
        Meteo.NUAGE: 0.25,
        Meteo.PLUIE: 0.05
    }, vent=vent),
    }
)

config_saison_marais = ConfigSaison(
    {Saison.PRINTEMPS: ConfigMeteo(probabilites={
        Meteo.SOLEIL: 0.05,
        Meteo.NUAGE: 0.20,
        Meteo.PLUIE: 0.75
    }, vent=vent),
    Saison.ETE: ConfigMeteo(probabilites={
        Meteo.SOLEIL: 0.1,
        Meteo.NUAGE: 0.20,
        Meteo.PLUIE: 0.7
    }, vent=vent),
    Saison.AUTOMNE: ConfigMeteo(probabilites={
        Meteo.SOLEIL: 0.02,
        Meteo.NUAGE: 0.08,
        Meteo.PLUIE: 0.9
    }, vent=vent),
    Saison.HIVER: ConfigMeteo(probabilites={
        Meteo.SOLEIL: 0.1,
        Meteo.NUAGE: 0.1,
        Meteo.PLUIE: 0.8
    }, vent=vent),
    }
)

config_global ={Biome.PLAINE: config_saison_plaine,
     Biome.DESERT: config_saison_desert,
     Biome.MARAIS: config_saison_marais}


