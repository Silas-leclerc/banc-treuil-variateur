"""Crée le projet TwinCAT du treuil par l'Automation Interface, puis le compile."""
import re
import sys
import time
import traceback
from pathlib import Path

import pythoncom
import win32com.client

RACINE = Path(__file__).resolve().parent.parent
AUTOMATE = RACINE / "automate"
DESTINATION = RACINE / "twincat"
NOM = "BancTreuil"
TWINCAT = Path(r"C:\Program Files (x86)\Beckhoff\TwinCAT\3.1")
CIBLE = "199.4.42.250.1.1"  # Usermode Runtime par défaut
LANGAGE_ST = 1  # 6 correspond au ladder
OCCUPE = {-2147418111, -2147417846}  # XAE occupé : il faut réessayer


def essayer(action, limite=120):
    fin = time.time() + limite
    while True:
        try:
            return action()
        except pythoncom.com_error as e:
            if e.hresult not in OCCUPE or time.time() > fin:
                raise
            time.sleep(0.5)


def enfants(noeud):
    nombre = essayer(lambda: noeud.ChildCount)
    return [essayer(lambda: noeud.Child(i).Name) for i in range(1, nombre + 1)]


def decouper(fichier):
    """Sépare la déclaration et le corps d'un fichier ST."""
    texte = fichier.read_text(encoding="utf-8")
    coupe = texte.rindex("END_VAR") + len("END_VAR")
    corps = re.sub(r"END_(FUNCTION_BLOCK|PROGRAM)\s*$", "", texte[coupe:])
    return texte[:coupe].replace("\n", "\r\n"), corps.strip().replace("\n", "\r\n")


def ouvrir_xae():
    """Reprend la fenêtre XAE déjà ouverte, sinon en lance une."""
    table = pythoncom.GetRunningObjectTable()
    contexte = pythoncom.CreateBindCtx(0)
    for moniker in table:
        nom = moniker.GetDisplayName(contexte, None)
        if "TcXaeShell.DTE" in nom:
            print("   Fenêtre trouvée :", nom)
            objet = table.GetObject(moniker).QueryInterface(pythoncom.IID_IDispatch)
            return win32com.client.Dispatch(objet)
    erreurs = []
    for version in ("15.0", "17.0"):
        try:
            return win32com.client.Dispatch(f"TcXaeShell.DTE.{version}")
        except pythoncom.com_error as e:
            erreurs.append(f"{version} : {e}")
    raise RuntimeError("TwinCAT XAE Shell injoignable. " + " | ".join(erreurs))


def modele_projet():
    trouves = list(TWINCAT.glob("Components/Base/PrjTemplate/TwinCAT Project.tsproj"))
    if not trouves:
        raise RuntimeError(f"Modèle de projet introuvable dans {TWINCAT}")
    return str(trouves[0])


def main():
    DESTINATION.mkdir(exist_ok=True)
    print("1. Ouverture de TwinCAT XAE Shell (cela peut prendre une minute)")
    dte = ouvrir_xae()
    essayer(lambda: setattr(dte.MainWindow, "Visible", True))
    essayer(lambda: setattr(dte, "UserControl", True))
    solution = essayer(lambda: dte.Solution)
    if essayer(lambda: solution.Projects.Count) and essayer(lambda: solution.Projects.Item(1).Name) == NOM:
        print("   Projet déjà ouvert : reprise")
        projet = essayer(lambda: solution.Projects.Item(1))
    elif any(DESTINATION.iterdir()):
        raise RuntimeError(f"{DESTINATION} contient déjà un projet : ouvre-le dans XAE avant de relancer.")
    else:
        essayer(lambda: solution.Create(str(DESTINATION), NOM))
        projet = essayer(lambda: solution.AddFromTemplate(modele_projet(), str(DESTINATION / NOM), NOM))
    systeme = essayer(lambda: projet.Object)

    print("2. Création du projet automate")
    plc = essayer(lambda: systeme.LookupTreeItem("TIPC"))
    if "Automate" not in enfants(plc):
        essayer(lambda: plc.CreateChild("Automate", 0, "", "Standard PLC Template"))
    base = "TIPC^Automate^Automate Project^"
    pous = essayer(lambda: systeme.LookupTreeItem(base + "POUs"))
    gvls = essayer(lambda: systeme.LookupTreeItem(base + "GVLs"))

    print("3. Copie du programme")
    decl, corps = decouper(AUTOMATE / "FB_Treuil.st")
    if "FB_Treuil" in enfants(pous):
        essayer(lambda: pous.DeleteChild("FB_Treuil"))
    fb = essayer(lambda: pous.CreateChild("FB_Treuil", 604, "", LANGAGE_ST))
    essayer(lambda: setattr(fb, "DeclarationText", decl))
    essayer(lambda: setattr(fb, "ImplementationText", corps))
    if "GVL_Banc" in enfants(gvls):
        essayer(lambda: gvls.DeleteChild("GVL_Banc"))
    gvl = essayer(lambda: gvls.CreateChild("GVL_Banc", 615, ""))
    texte = (AUTOMATE / "GVL_Banc.st").read_text(encoding="utf-8").replace("\n", "\r\n")
    essayer(lambda: setattr(gvl, "DeclarationText", texte))
    decl, corps = decouper(AUTOMATE / "MAIN.st")
    main_pou = essayer(lambda: systeme.LookupTreeItem(base + "POUs^MAIN"))
    essayer(lambda: setattr(main_pou, "DeclarationText", decl))
    essayer(lambda: setattr(main_pou, "ImplementationText", corps))

    print("4. Choix de la cible Usermode Runtime")
    try:
        essayer(lambda: systeme.SetTargetNetId(CIBLE))
    except pythoncom.com_error as e:
        print("   Cible à choisir à la main dans XAE :", e)

    print("5. Enregistrement et compilation")
    essayer(lambda: projet.Save())
    essayer(lambda: solution.SaveAs(str(DESTINATION / f"{NOM}.sln")))
    compilation = essayer(lambda: solution.SolutionBuild)
    essayer(lambda: compilation.Build(True), 300)
    echecs = essayer(lambda: compilation.LastBuildInfo)
    if echecs:
        try:
            liste = dte.ToolWindows.ErrorList.ErrorItems
            for i in range(1, liste.Count + 1):
                print("   -", liste.Item(i).Description, "| ligne", liste.Item(i).Line)
        except Exception as e:
            print("   Liste d'erreurs illisible :", e)
    print("COMPILATION REUSSIE" if echecs == 0 else f"ECHEC : {echecs} projet(s) en erreur")
    return echecs


if __name__ == "__main__":
    class Double:
        """Copie l'affichage dans un journal."""
        def __init__(self, flux, fichier):
            self.flux, self.fichier = flux, fichier
        def write(self, t):
            self.flux.write(t); self.fichier.write(t); self.fichier.flush()
        def flush(self):
            self.flux.flush()
    with open(RACINE / "journal_creation.txt", "w", encoding="utf-8") as f:
        sys.stdout = Double(sys.__stdout__, f)
        try:
            code = main()
        except Exception:
            print(traceback.format_exc())
            code = 1
    sys.stdout = sys.__stdout__
    sys.exit(1 if code else 0)
