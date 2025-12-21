import pygame
import numpy as np
from systemes.plante import PlanteSysteme

class RenduPlante:
    """
    Version optimisée utilisant des sprites pré-rendus.
    
    Au lieu de redessiner chaque plante à chaque frame,
    on pré-rend des sprites pour chaque combinaison (couleur, taille)
    et on les blitte simplement.
    
    Beaucoup plus rapide pour des milliers de plantes.
    """
    
    def __init__(self, cell_size: int, nb_couleurs: int = 20, nb_tailles: int = 5):
        """
        Initialise le renderer avec cache de sprites.
        
        Args:
            cell_size: Taille d'une cellule
            nb_couleurs: Nombre de couleurs pré-rendues
            nb_tailles: Nombre de tailles pré-rendues
        """
        self.cell_size = cell_size
        self.nb_couleurs = nb_couleurs
        self.nb_tailles = nb_tailles
        
        # Cache des sprites : [couleur_idx][taille_idx] = Surface
        self.sprites: list[list[pygame.Surface]] = []
        
        # Générer les sprites
        self._generer_sprites()
    
    def _generer_sprites(self) -> None:
        """Pré-rend tous les sprites possibles."""
        self.sprites = []
        
        for c_idx in range(self.nb_couleurs):
            row = []
            # Calculer la couleur pour cet index
            t = c_idx / (self.nb_couleurs - 1)  # 0 à 1
            couleur = self._couleur_pour_t(t)
            
            for t_idx in range(self.nb_tailles):
                # Calculer la taille pour cet index
                taille = 0.3 + (t_idx / (self.nb_tailles - 1)) * 0.5  # 0.3 à 0.8
                
                # Créer le sprite
                sprite = self._creer_sprite(couleur, taille)
                row.append(sprite)
            
            self.sprites.append(row)
    
    def _couleur_pour_t(self, t: float) -> tuple[int, int, int]:
        """Calcule la couleur pour un t donné (0=bleu, 1=jaune)."""
        if t < 0.5:
            r = int(59 + t * 2 * (124 - 59))
            g = int(130 + t * 2 * (179 - 130))
            b = int(246 + t * 2 * (66 - 246))
        else:
            r = int(124 + (t - 0.5) * 2 * (234 - 124))
            g = 179
            b = int(66 + (t - 0.5) * 2 * (8 - 66))
        return (r, g, b)
    
    def _creer_sprite(self, couleur: tuple, taille: float) -> pygame.Surface:
        """Crée un sprite pour une plante."""
        # Surface transparente
        size = self.cell_size
        sprite = pygame.Surface((size, size), pygame.SRCALPHA)
        
        cx = size // 2
        cy = size // 2
        
        couleur_tige = (34, 139, 34)
        
        hauteur_tige = int(size * taille * 0.6)
        rayon_tete = max(2, int(size * taille * 0.3))
        
        base_y = cy + size // 3
        sommet_y = base_y - hauteur_tige
        
        # Tige
        pygame.draw.line(sprite, couleur_tige, (cx, base_y), (cx, sommet_y), 2)
        
        # Feuilles (si grande taille)
        if taille > 0.5:
            feuille_y = base_y - hauteur_tige // 2
            pygame.draw.polygon(sprite, couleur_tige, [
                (cx - 2, feuille_y), (cx - 6, feuille_y - 3), (cx - 2, feuille_y - 2)
            ])
            pygame.draw.polygon(sprite, couleur_tige, [
                (cx + 2, feuille_y), (cx + 6, feuille_y - 3), (cx + 2, feuille_y - 2)
            ])
        
        # Tête
        pygame.draw.circle(sprite, couleur, (cx, sommet_y), rayon_tete)
        
        # Contour
        contour = tuple(max(0, c - 40) for c in couleur)
        pygame.draw.circle(sprite, contour, (cx, sommet_y), rayon_tete, 1)
        
        return sprite
    
    def dessiner(self, surface: pygame.Surface, plantes: PlanteSysteme) -> None:
        """
        Dessine toutes les plantes en utilisant les sprites.
        
        Beaucoup plus rapide car on fait juste des blit.
        """
        n = plantes._nb
        if n == 0:
            return
        
        vivantes = plantes.vivante[:n]
        indices = np.where(vivantes)[0]
        
        if len(indices) == 0:
            return
        
        x_arr = plantes.x[indices]
        y_arr = plantes.y[indices]
        r_soleil_arr = plantes.r_soleil[indices]
        energie_arr = plantes.energie[indices]
        
        # Calculer les indices de couleur et taille
        couleur_indices = np.clip(
            (r_soleil_arr / 2.0 * (self.nb_couleurs - 1)).astype(np.int32),
            0, self.nb_couleurs - 1
        )
        
        energie_norm = np.clip(energie_arr / 200.0, 0, 1)
        taille_indices = np.clip(
            (energie_norm * (self.nb_tailles - 1)).astype(np.int32),
            0, self.nb_tailles - 1
        )
        
        # Blit chaque sprite
        for i in range(len(indices)):
            sprite = self.sprites[couleur_indices[i]][taille_indices[i]]
            px = int(x_arr[i]) * self.cell_size
            py = int(y_arr[i]) * self.cell_size
            surface.blit(sprite, (px, py))

    

    