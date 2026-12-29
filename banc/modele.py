"""Modèle dynamique d'un treuil de levage entraîné par un variateur de 15 kW.

Chaîne simulée : réseau et disjoncteur HTA, redresseur à diodes, bus continu,
hacheur de freinage, onduleur, moteur, réducteur, charge suspendue, frein.
Convention : vitesse et couple positifs à la montée.
"""
from dataclasses import dataclass
from math import sqrt

G = 9.81


@dataclass
class Parametres:
    # Réseau et bus continu
    u_reseau: float = 400.0        # V, tension composée efficace
    r_reseau: float = 0.25         # ohm, impédance vue du bus
    r_precharge: float = 47.0      # ohm
    c_bus: float = 3.0e-3          # F
    p_auxiliaires: float = 60.0    # W, électronique du variateur
    r_freinage: float = 30.0       # ohm
    u_hacheur_on: float = 680.0    # V
    u_hacheur_off: float = 660.0   # V
    u_bus_min_couple: float = 350.0  # V, en dessous l'onduleur ne fournit plus de couple
    # Moteur
    couple_nominal: float = 95.0   # N.m
    couple_max: float = 142.0      # N.m, soit 150 %
    vitesse_nominale: float = 157.0  # rad/s
    courant_nominal: float = 29.0  # A
    courant_magnetisant: float = 12.0  # A
    r_stator: float = 0.35         # ohm
    tau_couple: float = 5.0e-3     # s, réponse de la boucle de courant
    kp: float = 6.0                # régulateur de vitesse
    ki: float = 40.0
    rampe: float = 157.0           # rad/s2
    # Mécanique
    masse: float = 1000.0          # kg
    rayon_tambour: float = 0.15    # m
    rapport: float = 23.55         # 1 m/s à la vitesse nominale
    inertie_moteur: float = 0.10   # kg.m2
    couple_frein: float = 200.0    # N.m
    retard_frein: float = 0.12     # s
    # Thermique
    t_ambiante: float = 30.0       # degrés C
    pertes_a: float = 8.0          # W/A
    pertes_b: float = 0.08         # W/A2
    rth_jonction: float = 0.08     # K/W, jonction vers dissipateur
    rth_ventile: float = 0.12      # K/W, dissipateur vers air, ventilateur en marche
    rth_arrete: float = 0.60       # K/W, ventilateur arrêté
    cth: float = 400.0             # J/K


@dataclass
class Commandes:
    """Sorties de l'automate."""
    contacteur: bool = False
    pontage_precharge: bool = False
    validation: bool = False
    desserrage_frein: bool = False
    ventilateur: bool = False
    consigne_vitesse: float = 0.0  # rad/s


@dataclass
class Defauts:
    """Défauts injectés par le banc."""
    freinage_coupe: bool = False       # résistance de freinage coupée
    ventilateur_bloque: bool = False
    disjoncteur_hta_ouvert: bool = False


class Treuil:
    PAS = 1.0e-4  # s, pas d'intégration

    def __init__(self, p=None):
        self.p = p or Parametres()
        self.cmd = Commandes()
        self.defauts = Defauts()
        self.t = 0.0
        self.u_bus = 0.0
        self.vitesse = 0.0
        self.hauteur = 5.0
        self.couple = 0.0
        self.courant = 0.0
        self.t_dissipateur = self.p.t_ambiante
        self.t_jonction = self.p.t_ambiante
        self.hacheur = False
        self.frein_serre = True
        self._t_frein = 0.0
        self._ref = 0.0
        self._integrale = 0.0

    @property
    def couple_charge(self):
        """Couple dû au poids, ramené au moteur."""
        return self.p.masse * G * self.p.rayon_tambour / self.p.rapport

    @property
    def inertie(self):
        return self.p.inertie_moteur + self.p.masse * (self.p.rayon_tambour / self.p.rapport) ** 2

    def avancer(self, duree):
        for _ in range(round(duree / self.PAS)):
            self._pas(self.PAS)

    def _pas(self, dt):
        self._frein(dt)
        self._onduleur(dt)
        self._mecanique(dt)
        self._bus(dt)
        self._thermique(dt)
        self.t += dt

    def _frein(self, dt):
        demande_serre = not self.cmd.desserrage_frein
        if demande_serre == self.frein_serre:
            self._t_frein = 0.0
        else:
            self._t_frein += dt
            if self._t_frein >= self.p.retard_frein:
                self.frein_serre = demande_serre
                self._t_frein = 0.0

    def _onduleur(self, dt):
        p = self.p
        actif = self.cmd.validation and self.u_bus > p.u_bus_min_couple
        if not actif:
            self._integrale = 0.0
            self._ref = self.vitesse
            self.couple = 0.0
            self.courant = 0.0
            return
        limite = p.rampe * dt
        ecart_ref = self.cmd.consigne_vitesse - self._ref
        self._ref += max(-limite, min(limite, ecart_ref))
        erreur = self._ref - self.vitesse
        brut = p.kp * erreur + self._integrale
        demande = max(-p.couple_max, min(p.couple_max, brut))
        if demande == brut:                      # anti-emballement de l'intégrale
            self._integrale += p.ki * erreur * dt
        self.couple += (demande - self.couple) * dt / p.tau_couple
        i_nominal_couple = sqrt(p.courant_nominal ** 2 - p.courant_magnetisant ** 2)
        i_couple = self.couple / p.couple_nominal * i_nominal_couple
        self.courant = sqrt(p.courant_magnetisant ** 2 + i_couple ** 2)

    def _mecanique(self, dt):
        moteur = self.couple - self.couple_charge
        if self.frein_serre:
            if self.vitesse == 0.0 and abs(moteur) <= self.p.couple_frein:
                return
            signe = 1.0 if (self.vitesse or moteur) > 0 else -1.0
            nouvelle = self.vitesse + (moteur - signe * self.p.couple_frein) / self.inertie * dt
            self.vitesse = 0.0 if nouvelle * signe <= 0 else nouvelle
        else:
            self.vitesse += moteur / self.inertie * dt
        self.hauteur += self.vitesse * self.p.rayon_tambour / self.p.rapport * dt

    @property
    def pertes_igbt(self):
        return self.p.pertes_a * self.courant + self.p.pertes_b * self.courant ** 2

    @property
    def puissance_bus(self):
        """Puissance prise sur le bus par l'onduleur, négative en récupération."""
        cuivre = 3 * self.p.r_stator * self.courant ** 2
        return self.couple * self.vitesse + cuivre + self.pertes_igbt

    def _bus(self, dt):
        p = self.p
        alimente = self.cmd.contacteur and not self.defauts.disjoncteur_hta_ouvert
        u_redresse = sqrt(2) * p.u_reseau if alimente else 0.0
        r = p.r_reseau + (0.0 if self.cmd.pontage_precharge else p.r_precharge)
        i_redresseur = max(0.0, (u_redresse - self.u_bus) / r)
        if self.u_bus > p.u_hacheur_on:
            self.hacheur = True
        elif self.u_bus < p.u_hacheur_off:
            self.hacheur = False
        i_frein = self.u_bus / p.r_freinage if self.hacheur and not self.defauts.freinage_coupe else 0.0
        i_charge = 0.0
        if self.u_bus > 10.0:
            i_charge = (self.puissance_bus + p.p_auxiliaires) / self.u_bus
        self.u_bus = max(0.0, self.u_bus + (i_redresseur - i_frein - i_charge) / p.c_bus * dt)

    def _thermique(self, dt):
        p = self.p
        souffle = self.cmd.ventilateur and not self.defauts.ventilateur_bloque
        rth = p.rth_ventile if souffle else p.rth_arrete
        fuite = (self.t_dissipateur - p.t_ambiante) / rth
        self.t_dissipateur += (self.pertes_igbt - fuite) / p.cth * dt
        self.t_jonction = self.t_dissipateur + self.pertes_igbt * p.rth_jonction
