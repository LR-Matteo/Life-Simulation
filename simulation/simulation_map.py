from monde.monde_global import GenerateurMonde, Monde, StrategyRepartition, ConfigGenerateur
from monde.biome import Biome
from environnement.saisons import Saison
from environnement.meteo import Meteo
from entite_bio.gestionnaire_plante import GestionnairePlante, ParamPlante
from entite_bio.plante import Plante
from monde.cellule import Cellule
import random



class SimulationMap:
    def __init__(
        self, 
        x: int, 
        y: int,
        params_plantes: ParamPlante = ParamPlante(), 
        ticks_par_jour: int = 24,
        jours_par_saison: int = 90,
        config_generateur: ConfigGenerateur = ConfigGenerateur(
            biomes=[Biome.PLAINE], 
            strategie=StrategyRepartition.UNIFORME
        ),
        saison_depart: Saison = Saison.PRINTEMPS,
        sigma: float = 0.005,
        avec_saison: bool = False
    ):
        # Monde
        self.monde = Monde(x, y, params_plantes)
        self.params_plantes = params_plantes
        self.monde.generer(GenerateurMonde(config_generateur), sigma=sigma,
                           nb_plantes_init=self.params_plantes.nb_plantes_init)      
        # Temps
        self.ticks_par_jour = ticks_par_jour
        self.jours_par_saison = jours_par_saison
        self.tick_actuel = 0
        self.jour_actuel = 0
        self.saison_actuelle = saison_depart
        self.annee_actuelle = 0

        
        # Compteur interne pour le jour dans la saison
        self._jour_dans_saison = 0
        self.avec_saison = avec_saison
    
    def get_biome_plante(self, plante: Plante)->Biome:
        return self.monde.get_cellule(x=plante.coord[0], y=plante.coord[1]).biome

    @property
    def gestionnaire_plantes(self):
        return self.monde.gestionnaire_plantes
    
    @property
    def grille(self):
        return self.monde.grille

    def tick(self):
        """Avance la simulation d'un tick."""
        self.tick_actuel += 1


        dict_biome_meteo = self.get_meteo()        
        
        for plante in list(self.monde.gestionnaire_plantes.plantes):
            b = dict_biome_meteo[plante.biome]
            plante.maj_energie(soleil=b.get(Meteo.SOLEIL), pluie=b.get(Meteo.PLUIE),
                                gain_max= self.params_plantes.gain_max, alpha=self.params_plantes.alpha,
                                energie_max = self.params_plantes.energie_max, 
                                contrainte_metabolique= self.params_plantes.contrainte_bio,
                                age_max=self.params_plantes.age_max)
            if plante.est_vivante is False:
                self.gestionnaire_plantes.kill_plante(plante)
                self.monde.get_cellule(x=plante.coord[0], y=plante.coord[1]).est_occupee_par = None
                
        

        
        # Vérifier changement de jour
        if self.tick_actuel >= self.ticks_par_jour:
            self._nouveau_jour()


        # Mise à jour météo
        for biome in self.monde.get_biomes_presents():
            self.monde.gestionnaires_meteo.get(biome).maj_meteo_par_tick(self.saison_actuelle)



    def get_cellules_libre_pour_graines(self, dic_plante: dict):
        plante: Plante = dic_plante.get('plante')

        dic_cel_libre_par_graine: dict[str, tuple[tuple[int, int], Cellule]] = {}
        num = 0
        for graine in dic_plante.get('nb_case'):
            num+=1
            cellules_dispo: list[Cellule] = []
            possibilites = [(graine,0), (-graine,0), (0, graine), (0, -graine)]
            for poss in possibilites:
                c = self.monde.get_cellule(x=plante.coord[0]+poss[0], y=plante.coord[1]+poss[1])
                if c is not None:
                    if c.est_occupee_par is None:
                        cellules_dispo.append(((plante.coord[0]+poss[0], plante.coord[1]+poss[1]),c))
            if len(cellules_dispo) > 0:
                cellule_choisie = random.choice(cellules_dispo)
                dic_cel_libre_par_graine[num] = cellule_choisie
        return dic_cel_libre_par_graine
                   

    def _nouveau_jour(self):
        """Gère le passage à un nouveau jour."""
        self.tick_actuel = 0
        self.jour_actuel += 1
        self._jour_dans_saison += 1



        liste_new_gen = self.gestionnaire_plantes.new_gen_element(k_graine=self.params_plantes.k_graine,
                                                                    vent=self.get_vent(),
                                                                    k_vent=self.params_plantes.k_vent)
        for dic in liste_new_gen:
            plante: Plante = dic.get('plante')
            if dic.get('nb_graine', 0) > 0:
                cellules_choisies = self.get_cellules_libre_pour_graines(dic)
                if len(cellules_choisies) > 0:
                    for graine in cellules_choisies:
                        c: Cellule = cellules_choisies[graine][1]
                        if c.est_occupee_par is not None:
                            continue
                        r_s = plante.mutation(proba_mutation=self.params_plantes.proba_mutation,
                                            sigma_mutation=self.params_plantes.sigma_mutation)
                        biome = c.biome
                        new_plante = Plante(cellules_choisies[graine][0], resistance_soleil=r_s, resistance_pluie= 2-r_s, biome=biome)
                        self.gestionnaire_plantes.plantes.append(new_plante)
                        c.est_occupee_par = new_plante

        for biome in self.monde.get_biomes_presents():
            # Mise à jour du vent (une fois par jour)
            self.monde.gestionnaires_meteo.get(biome).maj_vent()
        
        # Vérifier changement de saison si saisonnalité dans la simulation
        if self.avec_saison:
            if self._jour_dans_saison >= self.jours_par_saison:
                self._nouvelle_saison()
    
    def _nouvelle_saison(self):
        """Gère le passage à une nouvelle saison."""
        self._jour_dans_saison = 0
        self.saison_actuelle = self.saison_actuelle.suivante()
        
        # Vérifier nouvelle année
        if self.saison_actuelle == Saison.PRINTEMPS:
            self.annee_actuelle += 1
    
    def get_temps(self) -> dict:
        """Retourne l'état temporel actuel."""
        return {
            "tick": self.tick_actuel,
            "jour": self.jour_actuel,
            "jour_dans_saison": self._jour_dans_saison,
            "saison": self.saison_actuelle.value,
            "annee": self.annee_actuelle
        }
    
    def get_meteo(self) -> dict[Biome, dict[Meteo, float]]:
        dictionnaire = {}
        for biome in self.monde.get_biomes_presents():
            d = self.monde.gestionnaires_meteo.get(biome).obtenir_probas(self.saison_actuelle)
            dictionnaire[biome] = d
        return dictionnaire
    
    def get_vent(self) -> dict[Biome, float]:
        dic = {}
        for biome in self.monde.get_biomes_presents():
            dic[biome] = self.monde.gestionnaires_meteo.get(biome).vent
        return dic

    
    def __repr__(self):
        temps = self.get_temps()
        return (
            f"Simulation - Année {temps['annee']}, {temps['saison'].capitalize()}, "
            f"Jour {temps['jour_dans_saison'] + 1}/{self.jours_par_saison}, "
            f"Tick {temps['tick']}/{self.ticks_par_jour}"
        )
    

    
