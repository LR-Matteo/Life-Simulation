Pour executer la simulation il faut aller dans main.py

Fonction afficher_simulation

biomes: list[Biome]
Liste des biomes présents dans la simulation (ex : plaine, désert et marais).

strategie: StrategyRepartition
Stratégie utilisée pour répartir les biomes sur la carte (uniforme, aléatoire, proportionnelle…).

seed: int | None
Graine aléatoire permettant de reproduire exactement la même simulation.

proportions: dict[Biome, float] | None
Proportions relatives de chaque biome si une stratégie basée sur les proportions est utilisée.

dimension: tuple[int, int]
Taille de la grille de simulation (largeur, hauteur).

avec_saison: bool
Active ou désactive la gestion des saisons dans la simulation.

sigma: float
Intensité de la variabilité aléatoire (bruit) appliquée aux paramètres météos.

tick_par_jour: int
Nombre de ticks de simulation correspondant à une journée.

jours_par_saison: int
Durée d’une saison exprimée en nombre de jours.

saison_depart: Saison
Saison au début de la simulation.

duree_simulation: int
Durée totale de la simulation exprimée en nombre de ticks.

vue_tick: bool
Active l’affichage à chaque tick de la simulation.

vue_jour: bool
Active l’affichage journalier de la simulation.

vue_annee: bool
Active l’affichage annuel de la simulation.

params_plantes: ParamPlante | None
Paramètres biologiques et dynamiques des plantes utilisées dans la simulation.

afficher_meteo: bool
Active l’affichage des informations météorologiques.

frequence_stats: int | None
Fréquence (en ticks) à laquelle les statistiques sont calculées et affichées.

diagnostic: bool
Active un mode diagnostic pour afficher des informations internes de débogage.

Classe ParamPlante

nb_plantes_init: int
Nombre initial de plantes présentes au début de la simulation.

r_soleil_init: float
Coefficient initial de rendement lié à l’ensoleillement.

r_pluie_init: float
Coefficient initial de rendement lié à la pluie.

gain_max: float
Gain énergétique maximal qu’une plante peut obtenir.

alpha: float
Paramètre de croissance influençant la vitesse ou l’efficacité du gain énergétique.

k_graine: int
Portée ou nombre de graines produites par reproduction en moyenne. Voir entite_bio.modele_croissance_plante.py

k_vent: int
Influence du vent sur la dispersion des graines. Voir entite_bio.modele_croissance_plante.py

proba_mutation: float
Probabilité qu’une mutation survienne lors de la reproduction.

sigma_mutation: float
Amplitude des variations introduites par une mutation.

energie_max: int
Énergie maximale qu’une plante peut stocker.

contrainte_biologique: float
Facteur limitant la croissance ou la survie des plantes (stress biologique) liée à l'âge.

age_max: int
Âge maximal d’une plante exprimé en nombre de ticks.