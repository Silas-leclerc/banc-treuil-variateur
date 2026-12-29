"""Essais de recette de l'automate, treuil en boucle fermée."""


def demarrer(b, sens, duree=2.5):
    b.ordres["marche"] = True
    assert b.jusqua(lambda b: b.sorties["etape"] == 2, 2) is not None
    b.ordres[sens] = True
    b.pendant(duree)
    assert b.sorties["etape"] == 5


def verifier_repli(b, defaut):
    """Défaut mémorisé, énergie coupée, frein serré, charge arrêtée et tenue."""
    b.pendant(1.0)
    s = b.sorties
    assert s["etape"] == 9 and s[defaut]
    assert not (s["contacteur"] or s["validation"] or s["desserrage"])
    assert s["ventilateur"]
    assert b.treuil.frein_serre and b.treuil.vitesse == 0


def test_E01_precharge_avant_pontage(banc):
    banc.ordres["marche"] = True
    while banc.sorties.get("etape") != 2:
        assert not banc.sorties.get("pontage")
        banc.cycle()
        assert banc.t < 2
    assert banc.treuil.u_bus > 500


def test_E02_montee_sans_recul_de_la_charge(banc):
    banc.ordres["marche"] = True
    banc.pendant(1)
    h0 = mini = banc.treuil.hauteur
    banc.ordres["montee"] = True
    t_validation = t_desserrage = None
    for _ in range(250):
        banc.cycle()
        mini = min(mini, banc.treuil.hauteur)
        if t_validation is None and banc.sorties["validation"]:
            t_validation = banc.t
        if t_desserrage is None and banc.sorties["desserrage"]:
            t_desserrage = banc.t
    assert t_desserrage - t_validation >= 0.19  # moteur magnétisé avant de lâcher la charge
    assert banc.treuil.vitesse > 150
    assert h0 - mini < 0.02


def test_E03_arret_normal(banc):
    demarrer(banc, "montee")
    banc.ordres["montee"] = False
    assert banc.jusqua(lambda b: b.sorties["etape"] == 2, 3) is not None
    assert banc.treuil.frein_serre and banc.treuil.vitesse == 0


def test_E04_descente_normale_sans_defaut(banc):
    demarrer(banc, "descente")
    banc.pendant(1)
    assert banc.sorties["etape"] == 5 and banc.u_max < 700


def test_E05_surtension_du_bus(banc):
    demarrer(banc, "descente")
    banc.treuil.defauts.freinage_coupe = True
    banc.jusqua(lambda b: b.treuil.u_bus > 750, 1)
    delai = banc.jusqua(lambda b: not b.treuil.cmd.validation, 1)
    assert delai is not None and delai <= 0.03
    verifier_repli(banc, "surtension")
    assert banc.u_max < 850


def test_E06_disjoncteur_hta_en_montee(banc):
    demarrer(banc, "montee")
    banc.treuil.defauts.disjoncteur_hta_ouvert = True
    delai = banc.jusqua(lambda b: not b.treuil.cmd.validation, 1)
    assert delai is not None and delai <= 0.03
    verifier_repli(banc, "disjoncteur")


def test_E07_disjoncteur_hta_en_descente(banc):
    """Le bus reste alimenté par la charge : seul le contact du disjoncteur alerte."""
    demarrer(banc, "descente")
    banc.treuil.defauts.disjoncteur_hta_ouvert = True
    delai = banc.jusqua(lambda b: not b.treuil.cmd.validation, 1)
    assert delai is not None and delai <= 0.03
    assert not banc.sorties["sous_tension"]
    verifier_repli(banc, "disjoncteur")


def test_E08_perte_de_refroidissement(banc):
    demarrer(banc, "montee")
    banc.treuil.defauts.ventilateur_bloque = True
    banc.treuil.t_dissipateur = 80.0  # variateur déjà chaud, pour raccourcir l'essai
    t_alarme = banc.jusqua(lambda b: b.sorties["alarme_temperature"], 60)
    assert t_alarme is not None and banc.sorties["etape"] == 5
    t_defaut = banc.jusqua(lambda b: b.sorties["temperature"], 120)
    assert t_defaut is not None
    assert banc.treuil.t_jonction < 125
    verifier_repli(banc, "temperature")


def test_E09_acquittement_refuse_si_la_cause_persiste(banc):
    demarrer(banc, "montee")
    banc.treuil.defauts.disjoncteur_hta_ouvert = True
    banc.pendant(1)
    banc.ordres["acquit"] = True
    banc.pendant(0.5)
    assert banc.sorties["etape"] == 9 and banc.sorties["disjoncteur"]


def test_E10_pas_de_redemarrage_intempestif(banc):
    demarrer(banc, "montee")
    banc.treuil.defauts.disjoncteur_hta_ouvert = True
    banc.pendant(1)
    banc.treuil.defauts.disjoncteur_hta_ouvert = False
    banc.ordres["acquit"] = True
    banc.pendant(3)
    assert banc.sorties["etape"] == 2 and banc.treuil.vitesse == 0
    banc.ordres["montee"] = False
    banc.pendant(0.1)
    banc.ordres["montee"] = True
    banc.pendant(2)
    assert banc.sorties["etape"] == 5
