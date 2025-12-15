from simulation.simulation_map import SimulationMap
from environnement.meteo import Meteo
from environnement.saisons import Saison
import matplotlib.pyplot as plt
from monde.monde_global import ConfigGenerateur, StrategyRepartition
from entite_bio.gestionnaire_plante import ParamPlante
from monde.biome import Biome
import numpy as np
import time

biomes_possibles = [Biome.PLAINE, Biome.DESERT, Biome.MARAIS]


def afficher_simulation(
    biomes: list[Biome] = [Biome.PLAINE],
    strategie: StrategyRepartition = StrategyRepartition.UNIFORME,
    seed: int | None = None,
    proportions: dict[Biome, float] | None = None,
    dimension: tuple[int, int] = (100, 100),
    avec_saison: bool = False,
    sigma: float = 0.005,
    tick_par_jour: int = 24,
    jours_par_saison: int = 90,
    saison_depart: Saison = Saison.PRINTEMPS,
    duree_simulation: int = 10 * 4 * 90 * 24 - 1,
    vue_tick: bool = False,
    vue_jour: bool = True,
    vue_annee: bool = False,
    params_plantes: ParamPlante | None = None,
    afficher_meteo: bool = False,
    frequence_stats: int | None = None,
    diagnostic: bool = False
):
    """
    Simule et affiche l'évolution du monde.
    
    Args:
        afficher_meteo: Si False, n'affiche pas les graphiques météo
        frequence_stats: Fréquence de collecte des stats (None = chaque tick, 24 = chaque jour)
        diagnostic: Si True, affiche les temps d'exécution
    """
    # Configuration et création de la simulation
    config = ConfigGenerateur(
        biomes=biomes,
        strategie=strategie,
        seed=seed,
        proportions=proportions
    )

    simulation = SimulationMap(
        x=dimension[0],
        y=dimension[1],
        config_generateur=config,
        avec_saison=avec_saison,
        sigma=sigma,
        ticks_par_jour=tick_par_jour,
        jours_par_saison=jours_par_saison,
        saison_depart=saison_depart,
        params_plantes=params_plantes
    )

    # === FONCTION POUR COLLECTER LES STATS PLANTES ===
    def collecter_stats_plantes(sim: SimulationMap) -> dict:
        """Collecte les statistiques des plantes par biome."""
        stats = {
            b: {
                'vivantes': 0,
                'r_soleil_sum': 0,
                'r_pluie_sum': 0,
                'energie_sum': 0,
            }
            for b in biomes
        }
        
        # Parcourir les plantes vivantes
        for plante in sim.gestionnaire_plantes.plantes:
            b = plante.biome
            if b not in stats:
                continue
            
            stats[b]['vivantes'] += 1
            stats[b]['r_soleil_sum'] += plante.resistance_soleil
            stats[b]['r_pluie_sum'] += plante.resistance_pluie
            stats[b]['energie_sum'] += plante.energie_actuelle
        
        # Calculer les moyennes
        return {
            b: {
                'vivantes': s['vivantes'],
                'r_soleil_moy': s['r_soleil_sum'] / s['vivantes'] if s['vivantes'] > 0 else 0,
                'r_pluie_moy': s['r_pluie_sum'] / s['vivantes'] if s['vivantes'] > 0 else 0,
                'energie_moy': s['energie_sum'] / s['vivantes'] if s['vivantes'] > 0 else 0
            }
            for b, s in stats.items()
        }

    # === INITIALISATION ===
    freq = frequence_stats if frequence_stats else 1
    
    # Diagnostic
    t_total_start = time.perf_counter() if diagnostic else 0
    t_tick = 0
    t_stats = 0
    n_plantes_debut = len(simulation.gestionnaire_plantes.plantes) if diagnostic else 0

    # Historique initial
    historique_meteo = [{
        'temps': simulation.get_temps(),
        'meteo': simulation.get_meteo(),
        'vent': simulation.get_vent()
    }] if afficher_meteo else []
    
    historique_plantes = [{
        'temps': simulation.get_temps(),
        'plantes': collecter_stats_plantes(simulation)
    }] if params_plantes else []

    # === BOUCLE DE SIMULATION ===
    for i in range(duree_simulation):
        t0 = time.perf_counter() if diagnostic else 0
        simulation.tick()
        if diagnostic:
            t_tick += time.perf_counter() - t0
        
        # Collecter météo seulement si nécessaire
        if afficher_meteo:
            historique_meteo.append({
                'temps': simulation.get_temps(),
                'meteo': simulation.get_meteo(),
                'vent': simulation.get_vent()
            })
        
        # Collecter stats plantes selon la fréquence
        if params_plantes and (i + 1) % freq == 0:
            t0 = time.perf_counter() if diagnostic else 0
            historique_plantes.append({
                'temps': simulation.get_temps(),
                'plantes': collecter_stats_plantes(simulation)
            })
            if diagnostic:
                t_stats += time.perf_counter() - t0
        
        # Progress
        if diagnostic and duree_simulation >= 10 and i % (duree_simulation // 10) == 0:
            n_plantes = len(simulation.gestionnaire_plantes.plantes)
            print(f"{100*i//duree_simulation}% - {n_plantes} plantes vivantes")

    # === DIAGNOSTIC ===
    if diagnostic:
        t_total = time.perf_counter() - t_total_start
        n_plantes_fin = len(simulation.gestionnaire_plantes.plantes)
        print(f"\n=== DIAGNOSTIC ===")
        print(f"Durée totale: {t_total:.2f}s")
        print(f"Temps tick(): {t_tick:.2f}s ({100*t_tick/t_total:.1f}%)")
        print(f"Temps stats:  {t_stats:.2f}s ({100*t_stats/t_total:.1f}%)")
        print(f"Plantes: {n_plantes_debut} → {n_plantes_fin}")
        print(f"Temps moyen par tick: {1000*t_tick/duree_simulation:.3f}ms")

    # === EXTRACTION DES DONNÉES MÉTÉO ===
    if afficher_meteo:
        data_meteo = {
            b: {'soleil': [], 'nuage': [], 'pluie': [], 'vent': []} 
            for b in biomes
        }
        for h in historique_meteo:
            for b in biomes:
                meteo_biome = h['meteo'].get(b, {})
                data_meteo[b]['soleil'].append(meteo_biome.get(Meteo.SOLEIL, 0))
                data_meteo[b]['nuage'].append(meteo_biome.get(Meteo.NUAGE, 0))
                data_meteo[b]['pluie'].append(meteo_biome.get(Meteo.PLUIE, 0))
                data_meteo[b]['vent'].append(h['vent'].get(b, 0))
    
    # === EXTRACTION DES DONNÉES PLANTES ===
    if params_plantes:
        data_plantes = {
            b: {
                'vivantes': [],
                'r_soleil_moy': [],
                'r_pluie_moy': [],
                'energie_moy': []
            }
            for b in biomes
        }
        for h in historique_plantes:
            for b in biomes:
                plantes_biome = h['plantes'].get(b, {})
                data_plantes[b]['vivantes'].append(plantes_biome.get('vivantes', 0))
                data_plantes[b]['r_soleil_moy'].append(plantes_biome.get('r_soleil_moy', 0))
                data_plantes[b]['r_pluie_moy'].append(plantes_biome.get('r_pluie_moy', 0))
                data_plantes[b]['energie_moy'].append(plantes_biome.get('energie_moy', 0))

    # === FONCTIONS UTILITAIRES ===
    def agreger(values: list, pas: int) -> list:
        """Agrège les valeurs par moyenne sur des intervalles de taille `pas`."""
        return [np.mean(values[i * pas:(i + 1) * pas]) for i in range(len(values) // pas)]

    def agreger_data(data: dict, pas: int) -> dict:
        """Agrège toutes les données d'un biome."""
        return {
            b: {k: agreger(v, pas) for k, v in d.items()}
            for b, d in data.items()
        }

    def plot_meteo(data: dict, x: range, titre: str):
        """Affiche les graphiques météo pour chaque biome."""
        for b in biomes:
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)
            fig.suptitle(f"{b.value.capitalize()} - {titre}", fontsize=14, fontweight='bold')
            
            ax1.plot(x, data[b]['soleil'], color='#fbbf24', label="Soleil", linewidth=1.5)
            ax1.plot(x, data[b]['nuage'], color='#94a3b8', label="Nuage", linewidth=1.5)
            ax1.plot(x, data[b]['pluie'], color='#60a5fa', label="Pluie", linewidth=1.5)
            ax1.set_ylabel("Probabilité")
            ax1.set_ylim(0, 1)
            ax1.legend(loc='upper right')
            ax1.set_title("Météo")
            ax1.grid(True, alpha=0.3)
            
            ax2.fill_between(x, data[b]['vent'], color='#4ade80', alpha=0.3)
            ax2.plot(x, data[b]['vent'], color='#22c55e', label="Vent", linewidth=1.5)
            ax2.set_ylabel("Intensité")
            ax2.set_xlabel(titre)
            ax2.set_ylim(0, 1)
            ax2.legend(loc='upper right')
            ax2.set_title("Vent")
            ax2.grid(True, alpha=0.3)
            
            plt.tight_layout()
        plt.show()

    def plot_plantes(data: dict, x: range, titre: str):
        """Affiche les graphiques des plantes pour chaque biome."""
        for b in biomes:
            fig, axes = plt.subplots(3, 1, figsize=(12, 10), sharex=True)
            fig.suptitle(f"{b.value.capitalize()} - Plantes - {titre}", fontsize=14, fontweight='bold')
            
            ax1 = axes[0]
            ax1.fill_between(x, data[b]['vivantes'], color='#22c55e', alpha=0.3, label="Vivantes")
            ax1.plot(x, data[b]['vivantes'], color='#16a34a', linewidth=1.5)
            ax1.set_ylabel("Nombre")
            ax1.legend(loc='upper right')
            ax1.set_title("Population")
            ax1.grid(True, alpha=0.3)
            
            ax2 = axes[1]
            ax2.plot(x, data[b]['r_soleil_moy'], color='#f59e0b', label="R. Soleil", linewidth=1.5)
            ax2.plot(x, data[b]['r_pluie_moy'], color='#3b82f6', label="R. Pluie", linewidth=1.5)
            ax2.axhline(y=1, color='gray', linestyle='--', alpha=0.5, label="Équilibre")
            ax2.set_ylabel("Résistance moyenne")
            ax2.set_ylim(0, 2)
            ax2.legend(loc='upper right')
            ax2.set_title("Résistances moyennes")
            ax2.grid(True, alpha=0.3)
            
            ax3 = axes[2]
            ax3.fill_between(x, data[b]['energie_moy'], color='#a855f7', alpha=0.3)
            ax3.plot(x, data[b]['energie_moy'], color='#9333ea', label="Énergie", linewidth=1.5)
            ax3.set_ylabel("Énergie moyenne")
            ax3.set_xlabel(titre)
            ax3.legend(loc='upper right')
            ax3.set_title("Énergie moyenne")
            ax3.grid(True, alpha=0.3)
            
            plt.tight_layout()
        plt.show()

    # === AFFICHAGE ===
    n_meteo = len(historique_meteo)
    n_plantes = len(historique_plantes)
    
    if vue_tick:
        if afficher_meteo and n_meteo > 0:
            plot_meteo(data_meteo, range(n_meteo), "Tick")
        if params_plantes and n_plantes > 0:
            plot_plantes(data_plantes, range(n_plantes), f"× {freq} Ticks")
    
    if vue_jour:
        pas_jour = tick_par_jour
        if afficher_meteo and n_meteo >= pas_jour:
            data_jour = agreger_data(data_meteo, pas_jour)
            plot_meteo(data_jour, range(n_meteo // pas_jour), "Jour")
        if params_plantes and n_plantes > 1:
            # Ajuster le pas selon la fréquence de collecte
            pas_plantes = max(1, pas_jour // freq)
            if n_plantes >= pas_plantes:
                data_plantes_jour = agreger_data(data_plantes, pas_plantes)
                plot_plantes(data_plantes_jour, range(n_plantes // pas_plantes), "Jour")
    
    if vue_annee:
        pas_annee = tick_par_jour * jours_par_saison * 4
        if afficher_meteo and n_meteo >= pas_annee:
            data_annee = agreger_data(data_meteo, pas_annee)
            plot_meteo(data_annee, range(n_meteo // pas_annee), "Année")
        if params_plantes and n_plantes > 1:
            pas_plantes_annee = max(1, pas_annee // freq)
            if n_plantes >= pas_plantes_annee:
                data_plantes_annee = agreger_data(data_plantes, pas_plantes_annee)
                plot_plantes(data_plantes_annee, range(n_plantes // pas_plantes_annee), "Année")



params = ParamPlante(sigma_mutation=0.25, proba_mutation=1, age_max=2*24, k_graine=1)

afficher_simulation(dimension=(20,20) ,biomes=[Biome.MARAIS, Biome.DESERT], duree_simulation=5*4*24*90, 
                    params_plantes=params,strategie=StrategyRepartition.BANDES_VERTICALES,
                    avec_saison=True, saison_depart=Saison.AUTOMNE, diagnostic=True, frequence_stats=24)
