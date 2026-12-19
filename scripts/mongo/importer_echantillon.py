"""
importer_echantillon.py  (echange E7)

Charge les 6 fichiers JSON de data/echantillon/ dans MongoDB.

- Chaque document est mis a jour sur son id_metier (upsert) : on peut
  relancer le script autant de fois qu'on veut, sans creer de doublon.
- La connexion vient du fichier .env, a la racine du projet
  (MONGO_URI et MONGO_DB). Rien de secret n'est ecrit dans le code.
- Les 6 fichiers sont lus et verifies AVANT de toucher a la base : si un
  fichier est abime, rien n'est importe.

A lancer depuis la racine du projet :
    python scripts/mongo/importer_echantillon.py
"""
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient, ReplaceOne
from pymongo.errors import PyMongoError

RACINE = Path(__file__).resolve().parents[2]
DOSSIER_ECHANTILLON = RACINE / "data" / "echantillon"

# Le nom de chaque fichier est aussi le nom de sa collection MongoDB.
COLLECTIONS = [
    "maladies",
    "symptomes",
    "medicaments",
    "substances_actives",
    "interactions",
    "sources",
]


def lire_fichier(nom, dossier=DOSSIER_ECHANTILLON):
    """Lit data/echantillon/<nom>.json et verifie sa forme. Renvoie la liste des fiches."""
    chemin = Path(dossier) / f"{nom}.json"
    if not chemin.exists():
        raise ValueError(f"fichier introuvable : {chemin}")
    try:
        with open(chemin, encoding="utf-8") as f:
            docs = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"{nom}.json n'est pas un JSON valide : {e}")

    if not isinstance(docs, list):
        raise ValueError(f"{nom}.json doit contenir une liste de fiches")

    deja_vus = set()
    for i, doc in enumerate(docs):
        if not isinstance(doc, dict):
            raise ValueError(f"{nom}.json, fiche {i} : ce n'est pas un objet")
        id_metier = doc.get("id_metier")
        if not isinstance(id_metier, str) or not id_metier:
            raise ValueError(f"{nom}.json, fiche {i} : id_metier manquant")
        if id_metier in deja_vus:
            raise ValueError(f"{nom}.json : id_metier en double : {id_metier}")
        deja_vus.add(id_metier)
    return docs


def importer_collection(db, nom, docs):
    """Met a jour (ou cree) chaque fiche sur son id_metier. Renvoie (nouvelles, modifiees, inchangees)."""
    collection = db[nom]
    # Garde-fou : MongoDB refusera lui-meme deux fiches avec le meme id_metier.
    collection.create_index("id_metier", unique=True)

    # Fiches deja en base (sans le champ technique _id). On compare avant
    # d'ecrire : seules les fiches nouvelles ou differentes sont reecrites.
    existantes = {}
    for fiche in collection.find({}, {"_id": 0}):
        if fiche.get("id_metier") is not None:
            existantes[fiche["id_metier"]] = fiche

    operations = []
    nouvelles = 0
    inchangees = 0
    for doc in docs:
        actuelle = existantes.get(doc["id_metier"])
        if actuelle is None:
            nouvelles += 1
        elif actuelle == doc:
            inchangees += 1
            continue
        operations.append(
            ReplaceOne({"id_metier": doc["id_metier"]}, doc, upsert=True)
        )

    modifiees = len(operations) - nouvelles
    if operations:
        collection.bulk_write(operations, ordered=False)
    return nouvelles, modifiees, inchangees


def importer(db, donnees):
    """Importe toutes les collections et verifie les comptages. Renvoie True si tout est bon."""
    ok = True
    print(f"{'collection':<20}{'fichier':>8}{'base':>8}{'nouvelles':>11}{'modifiees':>11}{'inchangees':>12}")
    for nom in COLLECTIONS:
        docs = donnees[nom]
        nouvelles, modifiees, inchangees = importer_collection(db, nom, docs)
        en_base = db[nom].count_documents({})
        print(f"{nom:<20}{len(docs):>8}{en_base:>8}{nouvelles:>11}{modifiees:>11}{inchangees:>12}")
        if en_base < len(docs):
            print(f"  ERREUR : {nom} contient moins de fiches que le fichier")
            ok = False
        elif en_base > len(docs):
            print(f"  Attention : {nom} contient {en_base - len(docs)} fiche(s) qui ne sont pas dans le fichier")
    return ok


def main():
    load_dotenv(RACINE / ".env")
    uri = os.getenv("MONGO_URI")
    nom_base = os.getenv("MONGO_DB")
    manquantes = [v for v, val in (("MONGO_URI", uri), ("MONGO_DB", nom_base)) if not val]
    if manquantes:
        print("ERREUR : variable(s) absente(s) du fichier .env : " + ", ".join(manquantes))
        print("Copiez .env.example en .env a la racine du projet.")
        sys.exit(1)

    # 1. Lire et verifier les 6 fichiers avant de toucher a la base.
    donnees = {}
    try:
        for nom in COLLECTIONS:
            donnees[nom] = lire_fichier(nom)
    except ValueError as e:
        print(f"ERREUR : {e}")
        print("Lancez d'abord scripts/mongo/echantillon.py depuis la racine du projet.")
        sys.exit(1)

    # 2. Se connecter (l'adresse n'est jamais affichee : elle peut contenir un mot de passe).
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    try:
        client.admin.command("ping")
    except PyMongoError:
        print("ERREUR : impossible de joindre MongoDB.")
        print("Verifiez que Docker Desktop est ouvert, puis lancez : docker compose up -d")
        sys.exit(1)
    print(f"Connexion OK, base : {nom_base}\n")

    # 3. Importer.
    try:
        ok = importer(client[nom_base], donnees)
    except PyMongoError as e:
        print(f"ERREUR MongoDB : {e}")
        sys.exit(1)
    finally:
        client.close()

    print()
    if ok:
        print("IMPORT : OK")
    else:
        print("IMPORT : des erreurs ont ete signalees ci-dessus")
        sys.exit(1)


if __name__ == "__main__":
    main()