from dataclasses import dataclass
from environnement.saisons import Saison
from environnement.config_meteo import ConfigMeteo


@dataclass
class ConfigSaison:
    config_meteo_saison : dict[Saison, ConfigMeteo]


