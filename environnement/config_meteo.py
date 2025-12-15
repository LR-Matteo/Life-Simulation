from dataclasses import dataclass, field

from environnement.meteo import Meteo



@dataclass
class ConfigMeteo:
    probabilites: dict[Meteo, float]
    vent: float = 0.3

    def __post__init__(self):
        total = sum(self.probabilites.values())
        assert abs(total - 1) < 0.01
        

        