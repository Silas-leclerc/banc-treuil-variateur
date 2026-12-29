"""Boucle fermée entre le treuil simulé et l'automate.

`automate` est tout objet avec une méthode cycle(entrees) -> sorties. Le programme
peut donc tourner en local ou dans TwinCAT, avec les mêmes essais.
"""
from collections import deque
from .modele import Treuil

CYCLE = 0.010  # s


class Banc:
    def __init__(self, automate, retard_cycles=1):
        self.automate = automate
        self.treuil = Treuil()
        self.ordres = dict(marche=False, montee=False, descente=False, acquit=False)
        self.sorties = {}
        # retard de transmission entre l'automate et le variateur
        self._file = deque([None] * retard_cycles)
        self.u_max = 0.0

    @property
    def t(self):
        return self.treuil.t

    def entrees(self):
        t = self.treuil
        return dict(self.ordres, disjoncteur=not t.defauts.disjoncteur_hta_ouvert,
                    frein_serre=t.frein_serre, u_bus=t.u_bus, vitesse=t.vitesse,
                    t_dissipateur=t.t_dissipateur)

    def cycle(self):
        self.sorties = self.automate.cycle(self.entrees())
        self._file.append(self.sorties)
        s = self._file.popleft()
        if s:
            c = self.treuil.cmd
            c.contacteur, c.pontage_precharge = s["contacteur"], s["pontage"]
            c.validation, c.desserrage_frein = s["validation"], s["desserrage"]
            c.ventilateur, c.consigne_vitesse = s["ventilateur"], s["consigne"]
        self.treuil.avancer(CYCLE)
        self.u_max = max(self.u_max, self.treuil.u_bus)

    def pendant(self, duree):
        for _ in range(round(duree / CYCLE)):
            self.cycle()

    def jusqua(self, condition, limite):
        """Avance jusqu'à la condition et renvoie la durée, ou None si la limite est atteinte."""
        t0 = self.t
        while self.t - t0 < limite:
            self.cycle()
            if condition(self):
                return self.t - t0
        return None
