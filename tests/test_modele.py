"""Validation du modèle seul : chaque résultat est comparé à un calcul à la main."""
from math import sqrt
import pytest
from banc.modele import Treuil


def pret():
    t = Treuil()
    t.cmd.contacteur = t.cmd.ventilateur = True
    t.avancer(1.0)
    t.cmd.pontage_precharge = True
    t.avancer(0.1)
    return t


def en_marche(vitesse, duree=2.0):
    t = pret()
    t.cmd.validation = True
    t.avancer(0.1)
    t.cmd.desserrage_frein = True
    t.avancer(0.3)
    t.cmd.consigne_vitesse = vitesse
    t.avancer(duree)
    return t


def test_precharge_63_pourcent_a_une_constante_de_temps():
    t = Treuil()
    t.p.p_auxiliaires = 0.0  # circuit RC pur, pour comparer à la formule
    t.cmd.contacteur = True
    t.avancer((t.p.r_precharge + t.p.r_reseau) * t.p.c_bus)
    assert t.u_bus == pytest.approx(0.632 * sqrt(2) * 400, rel=0.005)


def test_bus_a_vide():
    assert pret().u_bus == pytest.approx(566, abs=3)


def test_charge_tenue_frein_serre():
    t = pret()
    assert t.vitesse == 0 and t.hauteur == 5.0


def test_montee_couple_et_puissance():
    t = en_marche(157)
    assert t.vitesse == pytest.approx(157, rel=0.01)
    assert t.couple == pytest.approx(1000 * 9.81 * 0.15 / 23.55, rel=0.02)
    assert t.couple * t.vitesse == pytest.approx(9810, rel=0.03)  # m.g.v


def test_chute_libre_si_variateur_coupe_sans_frein():
    t = pret()
    t.cmd.desserrage_frein = True
    t.avancer(t.p.retard_frein + 0.1)
    assert t.vitesse == pytest.approx(-t.couple_charge / t.inertie * 0.1, rel=0.03)


def test_descente_le_hacheur_limite_le_bus():
    t = en_marche(-157, 1.5)
    maxi = 0
    for _ in range(500):
        t.avancer(0.001)
        maxi = max(maxi, t.u_bus)
    assert t.puissance_bus < 0
    assert 675 < maxi < 690


def test_descente_sans_freinage_le_bus_monte():
    t = en_marche(-157, 1.5)
    t.defauts.freinage_coupe = True
    u0, p = t.u_bus, -t.puissance_bus - t.p.p_auxiliaires
    t.avancer(0.03)
    assert t.u_bus == pytest.approx(sqrt(u0 ** 2 + 2 * p * 0.03 / t.p.c_bus), rel=0.01)


def test_disjoncteur_hta_en_montee_le_bus_s_effondre():
    t = en_marche(157)
    t.defauts.disjoncteur_hta_ouvert = True
    t.avancer(0.05)
    assert t.u_bus < 400


def test_disjoncteur_hta_en_descente_le_bus_reste_haut():
    """La charge alimente le bus : une détection par sous-tension seule raterait ce cas."""
    t = en_marche(-157, 1.5)
    t.defauts.disjoncteur_hta_ouvert = True
    t.avancer(0.3)
    assert t.u_bus > 600


def test_thermique_regime_etabli():
    t = pret()
    t.cmd.validation = True
    t.avancer(0.1)
    t.p.cth = 5.0  # accélère l'échauffement, sans changer la valeur finale
    t.avancer(5)
    assert t.t_dissipateur == pytest.approx(30 + t.pertes_igbt * 0.12, abs=0.5)


def test_ventilateur_bloque_echauffement():
    t = en_marche(0)
    t.defauts.ventilateur_bloque = True
    t0 = t.t_dissipateur
    t.avancer(5)
    pente = (t.pertes_igbt - (t0 - 30) / 0.6) / t.p.cth
    assert t.t_dissipateur - t0 == pytest.approx(pente * 5, rel=0.05)
