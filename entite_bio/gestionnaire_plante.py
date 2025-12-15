from entite_bio.plante import Plante
from monde.cellule import Cellule
from entite_bio.modele_croissance_plante import ModeleDevPlante
from monde.biome import Biome


class GestionnairePlante:

    def __init__(self, plantes: list[Plante] = []):
        self.plantes = plantes
        self.model_dev = ModeleDevPlante()
    
    def kill_plante(self, plante: Plante):
        self.plantes.remove(plante)

    def nb_graine_generee(self, plante: Plante, k: int) -> int:
        return self.model_dev.nb_graine(plante.energie_actuelle, plante.energie_initiale, k)

    def nb_case_graine(self, vent: float, k: int):
        return self.model_dev.nb_case_effet_vent(vent, k)
    
    def new_gen_element(self, k_graine: int, vent: dict[Biome,float], k_vent: int) -> list[dict]:
        elements = []
        for plante in self.plantes:
            el = {'plante': plante}
            if plante.est_vivante:
                nb_graine = self.nb_graine_generee(plante, k_graine)
                el['nb_graine'] = nb_graine
                el['nb_case'] = []
                for _ in range(nb_graine):
                    nb_case = self.nb_case_graine(vent.get(plante.biome), k_vent)
                    el['nb_case'].append(nb_case)
            elements.append(el)
        return elements
    
        
                    
    
class ParamPlante:
    def __init__(self, nb_plantes_init: int = 10,
                r_soleil_init: float = 1.0, r_pluie_init: float = 1.0, gain_max: float = 1.0, alpha: float = 1.125,
                k_graine: int = 5, k_vent: int = 3, proba_mutation: float = 0.1, sigma_mutation: float = 0.005, 
                energie_max: int = 200, contrainte_biologique: float = 0.1, age_max: int = 10*24):

        self.nb_plantes_init = nb_plantes_init
        self.r_soleil_init = r_soleil_init
        self.r_pluie_init = r_pluie_init
        self.gain_max = gain_max
        self.alpha = alpha
        self.k_graine = k_graine
        self.k_vent = k_vent
        self.proba_mutation = proba_mutation
        self.sigma_mutation = sigma_mutation
        self.energie_max = energie_max
        self.contrainte_bio = contrainte_biologique
        self.age_max = age_max

    
    


    

    


        