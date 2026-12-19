"""
creer_index.py : index des 6 collections MongoDB (FORMATS.md, section 4.7)

Un index est une table de recherche tenue a jour par MongoDB. Ici il sert a deux choses :
- empecher les doublons (index UNIQUE) : deux fiches avec le meme id_metier, ou deux
  interactions entre la meme paire de medicaments, sont refusees ;
- accelerer la recherche par mot (index TEXTE sur nom et synonymes).

Le script est rejouable : creer un index qui existe deja ne change rien.
Il verifie ensuite que les doublons sont bien refuses et que la recherche texte marche.

A lancer depuis la racine du projet, MongoDB allume :
    python scripts/mongo/creer_index.py
"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from pymongo import ASCENDING, MongoClient
from pymongo.errors import DuplicateKeyError, PyMongoError

RACINE = Path(__file__).resolve().parents[2]

COLLECTIONS = [
    "maladies", "symptomes", "medicaments", "substances_actives", "interactions", "sources",
]
# Seules ces collections ont un nom a chercher. MongoDB n'accepte qu'UN index texte par
# collection : le notre couvre nom ET synonymes.
COLLECTIONS_TEXTE = ["maladies", "symptomes", "medicaments", "substances_actives"]

NOM_INDEX_PAIRE = "paire_medicaments_unique"
NOM_INDEX_TEXTE = "texte_nom_synonymes"


def creer_index(db):
    """Cree tous les index. Renvoie la liste des lignes a afficher."""
    for nom in COLLECTIONS:
        # Meme definition que dans importer_echantillon.py : rien ne change s'il existe deja.
        db[nom].create_index("id_metier", unique=True)

    db["interactions"].create_index(
        [("medicament_a_id", ASCENDING), ("medicament_b_id", ASCENDING)],
        unique=True, name=NOM_INDEX_PAIRE,
    )

    for nom in COLLECTIONS_TEXTE:
        # default_language="none" : pas de racinisation ni de mots ignores (les noms
        # de maladies et de medicaments ne sont pas des phrases anglaises).
        db[nom].create_index(
            [("nom", "text"), ("synonymes", "text")],
            name=NOM_INDEX_TEXTE, default_language="none",
        )


def verifier_presence(db):
    """Verifie que les index attendus existent. Renvoie la liste des index manquants."""
    manquants = []
    for nom in COLLECTIONS:
        index = db[nom].index_information()
        if not any(i.get("unique") and i["key"] == [("id_metier", 1)] for i in index.values()):
            manquants.append(f"{nom}.id_metier (unique)")
    if NOM_INDEX_PAIRE not in db["interactions"].index_information():
        manquants.append(f"interactions.{NOM_INDEX_PAIRE}")
    for nom in COLLECTIONS_TEXTE:
        if NOM_INDEX_TEXTE not in db[nom].index_information():
            manquants.append(f"{nom}.{NOM_INDEX_TEXTE}")
    return manquants


def doublon_refuse(db, nom, modification):
    """
    Copie une fiche existante, applique `modification`, essaie de l'inserer.
    Renvoie True (refusee comme doublon), False (acceptee par erreur) ou None (rien a tester).
    """
    modele = db[nom].find_one({}, {"_id": 0})
    if modele is None:
        return None
    essai = dict(modele)
    modification(essai)
    try:
        resultat = db[nom].insert_one(essai)
    except DuplicateKeyError:
        return True
    db[nom].delete_one({"_id": resultat.inserted_id})  # acceptee par erreur : on la retire
    return False


def main():
    load_dotenv(RACINE / ".env")
    uri = os.getenv("MONGO_URI")
    nom_base = os.getenv("MONGO_DB")
    if not uri or not nom_base:
        print("ERREUR : MONGO_URI et MONGO_DB doivent etre dans le fichier .env")
        sys.exit(1)

    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    try:
        client.admin.command("ping")
    except PyMongoError:
        print("ERREUR : impossible de joindre MongoDB. Verifiez qu'il est demarre.")
        sys.exit(1)
    db = client[nom_base]
    print(f"Connexion OK, base : {nom_base}\n")

    ok = True
    try:
        try:
            creer_index(db)
        except DuplicateKeyError:
            print("ERREUR : des fiches en double empechent de creer un index unique.")
            print("Corrigez les doublons (meme id_metier, ou meme paire de medicaments), puis relancez.")
            sys.exit(1)

        manquants = verifier_presence(db)
        print("index id_metier unique (6 collections), paire de medicaments unique, "
              "texte sur nom et synonymes (4 collections)")
        if manquants:
            ok = False
            for m in manquants:
                print(f"  ERREUR : index manquant : {m}")
        else:
            print("  tous les index sont presents")

        print()
        tests = [
            ("meme id_metier refuse (maladies)",
             doublon_refuse(db, "maladies", lambda d: None)),
            ("meme id_metier refuse (interactions, autre paire)",
             doublon_refuse(db, "interactions", lambda d: d.update(
                 medicament_a_id="MED-998", medicament_b_id="MED-999"))),
            ("meme paire de medicaments refusee (interactions)",
             doublon_refuse(db, "interactions", lambda d: d.update(id_metier="INT-999"))),
        ]
        for libelle, resultat in tests:
            if resultat is None:
                print(f"  ignore  {libelle} : collection vide")
            else:
                print(f"  {'OK    ' if resultat else 'ERREUR'}  {libelle}")
                ok = ok and resultat

        # Recherche texte : on prend un mot du nom d'une maladie existante.
        maladie = db["maladies"].find_one({}, {"_id": 0, "nom": 1})
        if maladie:
            mot = maladie["nom"].split()[0]
            trouvees = db["maladies"].count_documents({"$text": {"$search": mot}})
            print(f"  {'OK    ' if trouvees else 'ERREUR'}  recherche texte '{mot}' : {trouvees} maladie(s)")
            ok = ok and trouvees > 0
    except PyMongoError as erreur:
        print(f"ERREUR MongoDB : {erreur}")
        sys.exit(1)
    finally:
        client.close()

    print()
    if ok:
        print("INDEX : OK")
    else:
        print("INDEX : des problemes sont signales ci-dessus")
        sys.exit(1)


if __name__ == "__main__":
    main()