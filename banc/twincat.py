"""Liaison ADS avec le programme automate exécuté dans TwinCAT 3."""
import time

import pyads

from .banc import CYCLE

NETID = "199.4.42.250.1.1"  # Usermode Runtime par défaut
ENTREES = {"marche": "xMarche", "montee": "xMontee", "descente": "xDescente", "acquit": "xAcquit",
           "disjoncteur": "xDisjoncteurFerme", "frein_serre": "xFreinSerre", "u_bus": "rUbus",
           "vitesse": "rVitesse", "t_dissipateur": "rTdissipateur"}
SORTIES = {"contacteur": "xContacteur", "pontage": "xPontage", "validation": "xValidation",
           "desserrage": "xDesserrage", "ventilateur": "xVentilateur", "consigne": "rConsigne",
           "etape": "iEtape", "surtension": "xDefSurtension", "sous_tension": "xDefSousTension",
           "disjoncteur": "xDefDisjoncteur", "temperature": "xDefTemperature",
           "precharge": "xDefPrecharge", "alarme_temperature": "xAlarmeTemperature"}


class AutomateTwinCAT:
    def __init__(self, netid=NETID):
        self.plc = pyads.Connection(netid, pyads.PORT_TC3PLC1)
        self.plc.open()
        # Redémarrage à froid : chaque essai part des valeurs initiales
        self.plc.write_control(pyads.ADSSTATE_RESET, 0, 0, pyads.PLCTYPE_INT)
        self.plc.write_control(pyads.ADSSTATE_RUN, 0, 0, pyads.PLCTYPE_INT)
        time.sleep(0.2)
        self._echeance = None
        self._noms = [f"GVL_Banc.{v}" for v in SORTIES.values()]

    def cycle(self, entrees):
        """Ecrit les mesures, attend la fin du cycle à l'horloge du PC, lit les commandes."""
        self.plc.write_list_by_name({f"GVL_Banc.{ENTREES[k]}": v for k, v in entrees.items()})
        maintenant = time.perf_counter()
        self._echeance = max((self._echeance or maintenant) + CYCLE, maintenant)
        while time.perf_counter() < self._echeance:
            pass
        lu = self.plc.read_list_by_name(self._noms)
        return {k: lu[f"GVL_Banc.{v}"] for k, v in SORTIES.items()}

    def fermer(self):
        self.plc.close()
