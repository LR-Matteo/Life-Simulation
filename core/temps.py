"""Gestion du temps de simulation."""

from config.constantes import TICKS_PAR_JOUR, JOURS_PAR_SAISON
from core.enums import SaisonIdx

class GestionnaireTemps:
    """Gère le temps : ticks, jours, saisons, années."""
    
    def __init__(self, ticks_par_jour: int = TICKS_PAR_JOUR, 
                 jours_par_saison: int = JOURS_PAR_SAISON):
        self.ticks_par_jour = ticks_par_jour
        self.jours_par_saison = jours_par_saison
        
        self.tick = 0
        self.jour = 0
        self.saison = SaisonIdx.PRINTEMPS
        self.annee = 0
        
        # Compteur global
        self.tick_total = 0
    
    def avancer_tick(self) -> dict:
        """Avance d'un tick. Retourne les événements déclenchés."""
        self.tick += 1
        self.tick_total += 1
        
        evenements = {
            'nouveau_jour': False,
            'nouvelle_saison': False,
            'nouvelle_annee': False
        }
        
        if self.tick >= self.ticks_par_jour:
            self.tick = 0
            self.jour += 1
            evenements['nouveau_jour'] = True
            
            if self.jour >= self.jours_par_saison:
                self.jour = 0
                self.saison = self.saison.suivante()
                evenements['nouvelle_saison'] = True
                
                if self.saison == SaisonIdx.PRINTEMPS:
                    self.annee += 1
                    evenements['nouvelle_annee'] = True
        
        return evenements
    
    def get_info(self) -> dict:
        """Retourne les infos de temps pour l'affichage."""
        return {
            'tick': self.tick,
            'jour': self.jour,
            'saison': self.saison,
            'annee': self.annee,
            'tick_total': self.tick_total
        }