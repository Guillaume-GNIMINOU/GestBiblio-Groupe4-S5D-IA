"""Stockage : lecture et écriture des fichiers JSON de GestBiblio. Les trois fichiers de données sont dans le dossier data/ : livres.json, membres.json, emprunts.json Chacun contient une liste de dictionnaires (voir la carte Trello « Conventions »). """

import json
from pathlib import Path

DOSSIER = Path(__file__).parent / "data"

LIVRES = "livres"
MEMBRES = "membres"
EMPRUNTS = "emprunts"
NOMS_VALIDES = (LIVRES, MEMBRES, EMPRUNTS)

def _verifier_nom(nom):
    """Lève un ValueError si 'nom' n'est pas livres, membres ou emprunts."""
    if nom not in NOMS_VALIDES:
        raise ValueError(f"Nom de fichier inconnu : {nom!r} (attendu : {NOMS_VALIDES})")

def charger(nom):
    """Renvoie la liste de data/<nom>.json, ou [] si le fichier est absent."""
    _verifier_nom(nom)
    try:
        with open(DOSSIER / f"{nom}.json", encoding="utf-8") as fichier:
            return json.load(fichier)
    except FileNotFoundError:
        return []

def sauvegarder(nom, donnees):
    """Écrit la liste dans un fichier temporaire, puis remplace l'ancien."""
    _verifier_nom(nom)
    DOSSIER.mkdir(parents=True, exist_ok=True)
    temporaire = DOSSIER / f"{nom}.tmp"
    with open(temporaire, "w", encoding="utf-8") as fichier:
        json.dump(donnees, fichier, ensure_ascii=False, indent=2)
    temporaire.replace(DOSSIER / f"{nom}.json")

def prochain_id(donnees):
    """Renvoie un nouvel identifiant entier (plus grand id existant + 1)."""
    return max((element["id"] for element in donnees), default=0) + 1
