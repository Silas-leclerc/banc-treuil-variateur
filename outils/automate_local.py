"""Exécute FB_Treuil sur le PC, sans TwinCAT, après compilation par compiler_local.sh."""
import ctypes
from pathlib import Path

SORTIES = ["contacteur", "pontage", "validation", "desserrage", "ventilateur", "consigne", "etape",
           "surtension", "sous_tension", "disjoncteur", "temperature", "precharge", "alarme_temperature"]
ENTREES = ["marche", "montee", "descente", "acquit", "disjoncteur", "frein_serre", "u_bus", "vitesse",
           "t_dissipateur"]
BIBLIOTHEQUE = Path(__file__).with_name("pont.so")
if not BIBLIOTHEQUE.exists():
    raise ImportError("Programme non compilé pour le PC")
lib = ctypes.CDLL(str(BIBLIOTHEQUE))


class AutomateLocal:
    def __init__(self):
        lib.raz()
        self.n = 0

    def cycle(self, entrees):
        e = (ctypes.c_double * len(ENTREES))(*(float(entrees[k]) for k in ENTREES))
        s = (ctypes.c_double * len(SORTIES))()
        self.n += 1
        lib.cycle(e, s, ctypes.c_longlong(self.n * 10_000_000))
        lu = dict(zip(SORTIES, s))
        return {k: v if k == "consigne" else int(v) if k == "etape" else bool(v) for k, v in lu.items()}
