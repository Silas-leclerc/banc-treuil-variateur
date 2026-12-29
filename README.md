# Banc de simulation d'un treuil entraîné par variateur

Programme automate d'un treuil de levage de 1 000 kg, testé sur une machine simulée en
Python. Le banc injecte des défauts et vérifie que l'automate coupe le couple, serre le
frein et mémorise le défaut.

Projet personnel **entièrement simulé sur PC** : aucun automate ni variateur réels.

![Surtension du bus continu](docs/defaut_surtension.png)

Vidéo (55 s) : [`docs/demo.mp4`](docs/demo.mp4). Analyse fonctionnelle : [`docs/analyse_fonctionnelle.md`](docs/analyse_fonctionnelle.md).

## État du projet

| Partie | État |
|---|---|
| Modèle Python du treuil et du variateur | 11 essais conformes |
| Programme automate en ST, exécuté en local | 10 essais des sécurités conformes |
| Projet TwinCAT 3 (build 4026) | Compilé, 0 erreur et 0 avertissement |
| Liaison ADS et exécution dans TwinCAT | Écrites, pas encore testées |

## Défauts injectés

| Défaut | Ce qui se passe | Réaction |
|---|---|---|
| Résistance de freinage coupée en descente | La charge renvoie son énergie, le bus dépasse 750 V | Arrêt sur surtension |
| Disjoncteur HTA ouvert | En descente, la charge maintient la tension du bus | Arrêt sur le contact du disjoncteur |
| Ventilateur bloqué | Le dissipateur dépasse 85 °C, puis 100 °C | Alarme, puis arrêt |

Le deuxième cas montre pourquoi une surveillance de sous-tension ne suffit pas.

## Contenu

| Dossier | Rôle |
|---|---|
| `automate` | Programme en texte structuré |
| `twincat` | Projet TwinCAT 3 |
| `banc` | Modèle de la machine, boucle d'essai, liaison ADS |
| `tests` | Essais pytest |
| `outils` | Création du projet TwinCAT, compilation locale |

## Lancer les essais

**Sans TwinCAT** (Linux, avec node et g++) : construire
[STruC++](https://github.com/Autonomy-Logic/STruCpp), puis

```
pip install pytest
STRUCPP=/chemin/vers/STruCpp sh outils/compiler_local.sh
python3 -m pytest -v
```

**Avec TwinCAT 3** (à valider) : ouvrir `twincat/BancTreuil.sln`, l'activer sur le Usermode
Runtime avec une licence d'essai, puis lancer `2_lancer_essais.bat`. Le script
`1_creer_projet.bat` recrée le projet TwinCAT à partir du dossier `automate`.

## Limites

- Les protections rapides d'un IGBT agissent en microsecondes, dans le variateur. Ici,
  l'automate travaille par cycles de 10 ms.
- L'arrêt d'urgence et la chaîne de sécurité câblée ne sont pas traités.
- Les paramètres du modèle sont des ordres de grandeur, pas ceux d'un matériel précis.

Silas KUIDJEU TCHOUA, élève ingénieur à l'ENIB. [Portfolio](https://silas-leclerc.github.io)
