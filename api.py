"""
API Flask pour exposer la simulation de plantes.
À placer à la racine de ton projet Python.

Lancer avec : python api.py
L'API sera disponible sur http://localhost:5000
"""

from flask import Flask, jsonify, request
from flask_cors import CORS

from simulation.simulation_map import SimulationMap
from environnement.meteo import Meteo
from environnement.saisons import Saison
from monde.monde_global import ConfigGenerateur, StrategyRepartition
from entite_bio.gestionnaire_plante import ParamPlante
from monde.biome import Biome

app = Flask(__name__)
CORS(app)  # Permet les requêtes cross-origin depuis le frontend

# Variable globale pour stocker la simulation en cours
simulation_active = None


def biome_from_string(s: str) -> Biome:
    """Convertit une string en Biome."""
    mapping = {
        'plaine': Biome.PLAINE,
        'desert': Biome.DESERT,
        'marais': Biome.MARAIS
    }
    return mapping.get(s.lower(), Biome.PLAINE)


def saison_from_string(s: str) -> Saison:
    """Convertit une string en Saison."""
    mapping = {
        'printemps': Saison.PRINTEMPS,
        'ete': Saison.ETE,
        'automne': Saison.AUTOMNE,
        'hiver': Saison.HIVER
    }
    return mapping.get(s.lower(), Saison.PRINTEMPS)


def strategie_from_string(s: str) -> StrategyRepartition:
    """Convertit une string en StrategyRepartition."""
    mapping = {
        'uniforme': StrategyRepartition.UNIFORME,
        'bandes_verticales': StrategyRepartition.BANDES_VERTICALES,
        'bandes_horizontales': StrategyRepartition.BANDES_HORIZONTALES
    }
    return mapping.get(s.lower(), StrategyRepartition.BANDES_VERTICALES)


@app.route('/api/init', methods=['POST'])
def init_simulation():
    """
    Initialise une nouvelle simulation.
    
    Body JSON attendu :
    {
        "dimension": [largeur, hauteur],
        "biomes": ["plaine", "desert", "marais"],
        "strategie": "bandes_verticales",
        "saison_depart": "printemps",
        "avec_saison": true,
        "params_plantes": {
            "nb_plantes_init": 10,
            "r_soleil_init": 1.0,
            "r_pluie_init": 1.0,
            "gain_max": 1.0,
            "alpha": 1.125,
            "k_graine": 5,
            "k_vent": 3,
            "proba_mutation": 0.1,
            "sigma_mutation": 0.15,
            "energie_max": 200,
            "contrainte_biologique": 0.1,
            "age_max": 240
        }
    }
    """
    global simulation_active
    
    data = request.json
    
    # Extraire les paramètres
    dimension = data.get('dimension', [30, 30])
    biomes_str = data.get('biomes', ['plaine'])
    strategie_str = data.get('strategie', 'bandes_verticales')
    saison_str = data.get('saison_depart', 'printemps')
    avec_saison = data.get('avec_saison', True)
    params_data = data.get('params_plantes', {})
    
    # Convertir les biomes
    biomes = [biome_from_string(b) for b in biomes_str]
    
    # Créer les paramètres de plantes
    params_plantes = ParamPlante(
        nb_plantes_init=params_data.get('nb_plantes_init', 10),
        r_soleil_init=params_data.get('r_soleil_init', 1.0),
        r_pluie_init=params_data.get('r_pluie_init', 1.0),
        gain_max=params_data.get('gain_max', 1.0),
        alpha=params_data.get('alpha', 1.125),
        k_graine=params_data.get('k_graine', 5),
        k_vent=params_data.get('k_vent', 3),
        proba_mutation=params_data.get('proba_mutation', 0.1),
        sigma_mutation=params_data.get('sigma_mutation', 0.15),
        energie_max=params_data.get('energie_max', 200),
        contrainte_biologique=params_data.get('contrainte_biologique', 0.1),
        age_max=params_data.get('age_max', 240)
    )
    
    # Créer la configuration
    config = ConfigGenerateur(
        biomes=biomes,
        strategie=strategie_from_string(strategie_str)
    )
    
    # Créer la simulation
    simulation_active = SimulationMap(
        x=dimension[0],
        y=dimension[1],
        config_generateur=config,
        avec_saison=avec_saison,
        saison_depart=saison_from_string(saison_str),
        params_plantes=params_plantes
    )
    
    return jsonify({
        'status': 'ok',
        'message': 'Simulation initialisée',
        'state': get_simulation_state()
    })


@app.route('/api/tick', methods=['POST'])
def do_tick():
    """Avance la simulation d'un tick."""
    global simulation_active
    
    if simulation_active is None:
        return jsonify({'status': 'error', 'message': 'Aucune simulation active'}), 400
    
    # Nombre de ticks à effectuer (par défaut 1)
    data = request.json or {}
    nb_ticks = data.get('nb_ticks', 1)
    
    for _ in range(nb_ticks):
        simulation_active.tick()
    
    return jsonify({
        'status': 'ok',
        'state': get_simulation_state()
    })


@app.route('/api/state', methods=['GET'])
def get_state():
    """Récupère l'état actuel de la simulation."""
    global simulation_active
    
    if simulation_active is None:
        return jsonify({'status': 'error', 'message': 'Aucune simulation active'}), 400
    
    return jsonify({
        'status': 'ok',
        'state': get_simulation_state()
    })


def get_simulation_state() -> dict:
    """Construit l'état complet de la simulation pour le frontend."""
    global simulation_active
    sim = simulation_active
    
    if sim is None:
        return {}
    
    # Récupérer les dimensions
    dimension_x = sim.monde.hauteur
    dimension_y = sim.monde.largeur
    
    # Construire la grille des biomes
    grille_biomes = []
    for y in range(dimension_y):
        row = []
        for x in range(dimension_x):
            cellule = sim.monde.get_cellule(x, y)
            if cellule:
                row.append(cellule.biome.value)
            else:
                row.append('plaine')
        grille_biomes.append(row)
    
    # Récupérer les plantes
    plantes = []
    for plante in sim.gestionnaire_plantes.plantes:
        if plante.est_vivante:
            plantes.append({
                'x': plante.coord[0],
                'y': plante.coord[1],
                'r_soleil': plante.resistance_soleil,
                'r_pluie': plante.resistance_pluie,
                'energie': plante.energie_actuelle,
                'age': plante.age,
                'biome': plante.biome.value
            })
    
    # Récupérer la météo par biome
    meteo = {}
    meteo_data = sim.get_meteo()
    for biome, valeurs in meteo_data.items():
        meteo[biome.value] = {
            'soleil': valeurs.get(Meteo.SOLEIL, 0),
            'nuage': valeurs.get(Meteo.NUAGE, 0),
            'pluie': valeurs.get(Meteo.PLUIE, 0)
        }
    
    # Récupérer le vent par biome
    vent = {}
    vent_data = sim.get_vent()
    for biome, valeur in vent_data.items():
        vent[biome.value] = valeur
    
    # Statistiques par biome
    stats_biomes = {}
    for biome in sim.monde.get_biomes_presents():
        plantes_biome = [p for p in plantes if p['biome'] == biome.value]
        nb = len(plantes_biome)
        stats_biomes[biome.value] = {
            'nb_plantes': nb,
            'r_soleil_moy': sum(p['r_soleil'] for p in plantes_biome) / nb if nb > 0 else 0,
            'r_pluie_moy': sum(p['r_pluie'] for p in plantes_biome) / nb if nb > 0 else 0,
            'energie_moy': sum(p['energie'] for p in plantes_biome) / nb if nb > 0 else 0
        }
    
    # Temps
    temps = sim.get_temps()
    
    return {
        'dimension': [dimension_x, dimension_y],
        'grille_biomes': grille_biomes,
        'plantes': plantes,
        'meteo': meteo,
        'vent': vent,
        'stats_biomes': stats_biomes,
        'temps': {
            'tick': temps.get('tick', 0),
            'jour': temps.get('jour', 0),
            'saison': temps.get('saison', 'printemps'),
            'annee': temps.get('annee', 0)
        },
        'nb_plantes_vivantes': len(plantes),
    }


@app.route('/api/reset', methods=['POST'])
def reset_simulation():
    """Réinitialise la simulation."""
    global simulation_active
    simulation_active = None
    return jsonify({'status': 'ok', 'message': 'Simulation réinitialisée'})


if __name__ == '__main__':
    print("🌱 API Simulation de Plantes")
    print("   Démarrage sur http://localhost:3000")
    print("   Endpoints disponibles :")
    print("   - POST /api/init   : Initialiser une simulation")
    print("   - POST /api/tick   : Avancer d'un ou plusieurs ticks")
    print("   - GET  /api/state  : Récupérer l'état actuel")
    print("   - POST /api/reset  : Réinitialiser")
    app.run(debug=True, port=3000)