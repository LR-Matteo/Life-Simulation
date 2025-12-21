"""Life Simulation - Version 2 : Monde + Météo."""

from config.parametres import ParamsSimulation, ParamsMeteo, ParamsPlante, ParamsHerbivore
from core.enums import BiomeIdx
from visualisation.moteur import VisualisationPygame
from stats.graphique import Graphique
import numpy as np

def main():
    print("=" * 50)
    print("🌤️  LIFE SIMULATION - Version 2 : Météo")
    print("=" * 50)
    
    params = ParamsSimulation(largeur=50, hauteur=40)
    params_meteo = ParamsMeteo(sigma=0.005)
    params_plantes = ParamsPlante(p_mutation=1, sigma_mutation=0.25, duree_vie=3*24, k_graine=2, k_vent=1, alpha=1.5)
    params_herbivores = ParamsHerbivore()

    
    visu = VisualisationPygame(params, params_meteo, params_plantes, params_herbivores, cell_size=16)
    visu.initialiser_biomes([BiomeIdx.PLAINE, BiomeIdx.DESERT, BiomeIdx.MARAIS])
    
    print("Contrôles: ESPACE = Pause | ESC = Quitter")
    visu.run(fps=5)
    graph = Graphique()
    graph.plantes_vivantes_biomes(np.array(visu.collecteur.nbs_plantes))
    graph.plantes_rs_biomes(np.array(visu.collecteur.r_soleil))

if __name__ == '__main__':
    main()