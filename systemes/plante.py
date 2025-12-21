import numpy as np
from systemes.monde import MondeSysteme
from config.parametres import ParamsPlante

class PlanteSysteme:

    def __init__(self, params: ParamsPlante, capacite: int, rng: np.random.Generator):
        
        self._capacite = capacite
        self.x = np.zeros(self._capacite, dtype=np.int16)
        self.y = np.zeros(self._capacite, dtype=np.int16)
        self.p_mutation = params.p_mutation
        self.k_graine = params.k_graine
        self.sigma_mutation = params.sigma_mutation
        self.duree_vie = params.duree_vie
        self.energie_max = params.energie_max
        self.k_vent = params.k_vent
        self.rng = rng
        self.age_max = params.duree_vie
        self.gain_max = params.gain_max
        self.alpha = params.alpha

        self.biome = np.zeros(self._capacite, dtype=np.int16)
        self.energie = np.zeros(self._capacite, dtype=np.float32)
        self.r_soleil = np.zeros(self._capacite, dtype=np.float32)
        self.age = np.zeros(self._capacite, dtype=np.int32)
        self.vivante = np.zeros(self._capacite, dtype=np.bool_)

        self._nb = 0

    @property
    def nb_vivantes(self) -> int:
        return int(np.sum(self.vivante[:self._nb]))
    
    @property
    def nb_vivantes_biomes(self) -> list[int]:
        biome_vivantes = self.biome[:self._nb][self.vivante[:self._nb]]
        return np.bincount(biome_vivantes)

    @property
    def r_pluie(self) -> np.ndarray:
        return 2 - self.r_soleil[:self._nb]
    
    def r_soleil_moy_biomes(self) -> list[list[float]]:
        n = self._nb
        v = self.vivante[:n]
        biome_v = self.biome[:n][v]
        r_soleil_v = self.r_soleil[:n][v]
        somme_b = np.bincount(biome_v)
        somme_r = np.bincount(biome_v, weights=r_soleil_v)
        moyenne = np.divide(somme_r, somme_b, where=somme_b>0)
        return moyenne.astype(np.float32)
    
    def initialiser(self, monde: MondeSysteme, nb_plantes: int):
        positions = self.rng.choice(
            monde.largeur * monde.hauteur, 
            size=min(nb_plantes, monde.largeur * monde.hauteur),
            replace=False
        )
        
        for i, pos in enumerate(positions):
            x = pos % monde.largeur
            y = pos // monde.largeur
            self._ajouter(x, y, monde.get_biome(x, y), 1)
            monde.occuper(x, y, i)

    def _ajouter(self, x: int, y: int, biome: int, r_soleil: float) -> int:
        """Ajoute une plante. Retourne son index."""
        if self._nb >= self._capacite:
            self._agrandir()
        
        i = self._nb
        self.x[i] = x
        self.y[i] = y
        self.biome[i] = biome
        self.r_soleil[i] = r_soleil
        self.energie[i] = self.energie_max / 2
        self.age[i] = 0
        self.vivante[i] = True
        self._nb += 1
        return i

    def maj_energie(self, soleil: np.ndarray, pluie: np.ndarray, monde: MondeSysteme) -> None:
        n = self._nb
        v = self.vivante[:n]

        vivantes_avant = self.vivante[:n].copy()
        
        self.maj_age()

        # Seuils optimaux
        s_opt = 0.5 *self.r_soleil[:n]
        p_opt = 0.5 *self.r_pluie
        
        soleil = soleil[self.biome[:n]]  # Shape: (n,)
        pluie = pluie[self.biome[:n]]
        
        # Stress
        stress = np.abs(s_opt - soleil[:n]) + np.abs(p_opt - pluie[:n])
        
        stress = np.where(stress <= 0.1, -0.1/stress, stress)
        
        # Delta énergie
        delta = self.gain_max - self.alpha * stress
        
        # Appliquer seulement aux vivantes
        self.energie[:n] = np.where(v, self.energie[:n] + delta, self.energie[:n])
        self.energie[:n] = np.clip(self.energie[:n], 0, self.energie_max)
        
        # Tuer celles à 0 énergie
        self.vivante[:n] &= (self.energie[:n] > 0)

        mortes_ce_tick = vivantes_avant & ~self.vivante[:n]
    
        # Récupérer les indices des plantes mortes
        indices_mortes = np.where(mortes_ce_tick)[0]
        
        # Libérer chaque cellule
        for idx in indices_mortes:
            monde.occupation[int(self.y[idx]), int(self.x[idx])] = -1
        
    
    def maj_age(self) -> None:
        n = self._nb
        self.age[:n] += 1
        self.vivante[:n] &= (self.age[:n] < self.age_max)
    
    def reproduire(self, monde: MondeSysteme, vent: np.ndarray) -> None:
        """Gère la reproduction de toutes les plantes."""
        n = self._nb
        v = self.vivante[:n]
        
        lambda_graine = self.k_graine * (self.energie[:n] / self.energie_max)
        
        # Tirage Poisson pour chaque plante (0 si morte)
        graines_par_plante = np.where(v, self.rng.poisson(lambda_graine), 0)
        
        # Nombre total de graines à traiter
        total_graines = int(np.sum(graines_par_plante))
        
        if total_graines == 0:
            return  # Rien à faire
        
        # Pour chaque graine, on a besoin de savoir de quelle plante mère elle vient
        indices_meres = np.repeat(np.arange(n), graines_par_plante)
        
        # Récupérer les infos des mères pour chaque graine
        x_meres = self.x[indices_meres]
        y_meres = self.y[indices_meres]
        biomes_meres = self.biome[indices_meres]
        r_soleil_meres = self.r_soleil[indices_meres]
        
        # Le vent dépend du biome de la mère
        vent_par_graine = vent[biomes_meres]
        
        # Distance = 1 + Poisson(k_vent * vent)
        lambda_vent = self.k_vent * vent_par_graine
        distances = 1 + self.rng.poisson(lambda_vent)
        
        # 0 = droite (+x), 1 = gauche (-x), 2 = bas (+y), 3 = haut (-y)
        directions = self.rng.integers(0, 4, size=total_graines)
        
        # Vecteurs de déplacement selon la direction
        # directions:  0      1       2      3
        dx = np.array([1,    -1,      0,     0])   # droite, gauche, rien, rien
        dy = np.array([0,     0,      1,    -1])   # rien, rien, bas, haut
        
        # Calculer les positions cibles
        x_cibles = x_meres + distances * dx[directions]
        y_cibles = y_meres + distances * dy[directions]
        
        # Une position est valide si elle est dans les limites du monde
        dans_limites = (
            (x_cibles >= 0) & (x_cibles < monde.largeur) &
            (y_cibles >= 0) & (y_cibles < monde.hauteur)
        )
        
        # Indices des graines avec position valide
        indices_valides = np.where(dans_limites)[0]
        
        if len(indices_valides) == 0:
            return
        
        # On doit traiter séquentiellement car :
        # - Plusieurs graines peuvent cibler la même cellule
        # - Une fois qu'on place une plante, la cellule n'est plus libre
        
        for idx in indices_valides:
            x_c = int(x_cibles[idx])
            y_c = int(y_cibles[idx])
            
            # Vérifier si la cellule est libre
            if not monde.est_libre(x_c, y_c):
                continue
            
            # --- Mutation ---
            r_s_mere = r_soleil_meres[idx]
            
            if self.rng.random() < self.p_mutation:
                # Mutation gaussienne
                delta = self.rng.normal(0, self.sigma_mutation)
                r_s_enfant = float(np.clip(r_s_mere + delta, 0, 2))
            else:
                # Pas de mutation
                r_s_enfant = float(r_s_mere)
            
            # --- Créer la plante enfant ---
            # Le biome est celui de la cellule cible (pas celui de la mère)
            biome_cible = monde.get_biome(x_c, y_c)
            
            idx_plante = self._ajouter(x_c, y_c, biome_cible, r_s_enfant)
            
            # Marquer la cellule comme occupée
            monde.occuper(x_c, y_c, idx_plante)

    
    def _agrandir(self) -> None:
        """Double la capacité des arrays."""
        nouvelle_capacite = self._capacite * 2
        
        for attr in ['x', 'y', 'biome', 'energie', 'r_soleil', 'age', 'vivante']:
            old = getattr(self, attr)
            new = np.zeros(nouvelle_capacite, dtype=old.dtype)
            new[:self._capacite] = old
            setattr(self, attr, new)
        
        self._capacite = nouvelle_capacite
    
    
    def get_donnees_affichage(self) -> dict:
        """Retourne les données nécessaires pour l'affichage."""
        v = self.vivante[:self._nb]
        return {
            'x': self.x[:self._nb][v],
            'y': self.y[:self._nb][v],
            'r_soleil': self.r_soleil[:self._nb][v],
            'energie': self.energie[:self._nb][v]
        }