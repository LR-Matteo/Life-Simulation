from enum import Enum

class Saison(Enum):
    ETE = "ete"
    AUTOMNE = "automne"
    HIVER = "hiver"
    PRINTEMPS = "printemps"

    def suivante(self) -> "Saison":
        """Retourne la saison suivante (cyclique)."""
        membres = list(Saison)
        index_actuel = membres.index(self)
        index_suivant = (index_actuel + 1) % len(membres)
        return membres[index_suivant]    


