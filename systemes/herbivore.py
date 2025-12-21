import numpy as np
from config.parametres import ParamsHerbivore
from systemes.monde import MondeSysteme

class HerbivoreSysteme:

    def __init__(self, params: ParamsHerbivore, capacite: int, rng: np.random.Generator):

        self.rng = rng
        self._capacite = capacite
        self.x = np.zeros(self._capacite, dtype=np.int16)
        self.y = np.zeros(self._capacite, dtype=np.int16)
        self.energie = np.zeros(self._capacite, dtype=np.float32)
        self.age = np.zeros(self._capacite, dtype=np.int32)
        self.vivant = np.zeros(self._capacite, dtype=np.bool_)
        self.vue = np.zeros(self._capacite, dtype=np.float32)
        self.vitesse = np.zeros(self._capacite, dtype=np.float32)
        self.params = params
        self._nb = 0
    

    def initialiser(self, monde: MondeSysteme, nb_herbivore: int):
        positions = self.rng.choice(
            monde.largeur * monde.hauteur, 
            size=min(nb_herbivore, monde.largeur * monde.hauteur),
            replace=False
        )

        for i, pos in enumerate(positions):
            x = pos % monde.largeur
            y = pos // monde.largeur
            self._ajouter(x, y)
            monde.occuper(x, y, i)

    def _ajouter(self, x: int, y: int) -> int:
        """Ajoute un herbivore. Retourne son index."""
        if self._nb >= self._capacite:
            self._agrandir()
        
        i = self._nb
        self.x[i] = x
        self.y[i] = y
        self.energie[i] = self.params.energie_init
        self.age[i] = 0
        self.vivant[i] = True
        self._nb += 1
        return i
    
    def _agrandir(self) -> None:
        """Double la capacité des arrays."""
        nouvelle_capacite = self._capacite * 2
        
        for attr in ['x', 'y', 'energie', 'age', 'vivant', 'vue', 'vitesse']:
            old = getattr(self, attr)
            new = np.zeros(nouvelle_capacite, dtype=old.dtype)
            new[:self._capacite] = old
            setattr(self, attr, new)
        
        self._capacite = nouvelle_capacite
        
    

        