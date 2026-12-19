"""
creer_comptes.py : les deux comptes MongoDB du projet

- biograph_import  : role dbOwner sur la base du projet. Il sert aux scripts de donnees
                     (import, schemas, index) : il lit, ecrit et gere la base.
- biograph_lecture : role read sur la base du projet. Il sert a l'API (backend/acces_mongo.py) :
                     il peut LIRE, jamais ecrire ni supprimer. Si l'API est piratee, les
                     donnees ne peuvent pas etre modifiees par ce compte.

Les mots de passe ne sont JAMAIS dans le code ni sur GitHub : ils viennent du fichier .env
(MONGO_IMPORT_PASSWORD et MONGO_LECTURE_PASSWORD), qui reste sur votre ordinateur.

Le script est rejouable : si un compte existe deja, son mot de passe et son role sont
remis a jour. Il ne touche pas aux fiches.

A lancer depuis la racine du projet, MongoDB allume :
    python scripts/mongo/creer_comptes.py
"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import OperationFailure, PyMongoError
from pymongo.uri_parser import parse_uri

RACINE = Path(__file__).resolve().parents[2]

COMPTES = [
    {"nom": "biograph_import", "role": "dbOwner", "variable": "MONGO_IMPORT_PASSWORD"},
    {"nom": "biograph_lecture", "role": "read", "variable": "MONGO_LECTURE_PASSWORD"},
]
COLLECTION_TEST = "_test_ecriture"  # collection temporaire, supprimee apres chaque essai
CODE_NON_AUTORISE = 13  # MongoDB : "Unauthorized"


def lire_mots_de_passe():
    """Lit les mots de passe dans .env et verifie qu'ils sont acceptables. Renvoie un dict."""
    mots = {}
    erreurs = []
    for compte in COMPTES:
        valeur = os.getenv(compte["variable"])
        if not valeur:
            erreurs.append(f"{compte['variable']} est absent du fichier .env")
        elif len(valeur) < 12 or not valeur.isalnum():
            erreurs.append(f"{compte['variable']} : au moins 12 caracteres, lettres et chiffres seulement")
        else:
            mots[compte["nom"]] = valeur
    if len(set(mots.values())) < len(mots):
        erreurs.append("les deux mots de passe doivent etre differents")
    return mots, erreurs


def client_pour(hote, port, nom_base, utilisateur=None, mot_de_passe=None):
    options = {"host": hote, "port": port, "serverSelectionTimeoutMS": 5000}
    if utilisateur:
        options.update(username=utilisateur, password=mot_de_passe, authSource=nom_base)
    return MongoClient(**options)


def creer_ou_mettre_a_jour(db, nom, mot_de_passe, role):
    """Cree le compte, ou met a jour son mot de passe et son role. Renvoie 'cree' ou 'mis a jour'."""
    roles = [{"role": role, "db": db.name}]
    if db.command("usersInfo", nom)["users"]:
        db.command("updateUser", nom, pwd=mot_de_passe, roles=roles)
        return "mis a jour"
    db.command("createUser", nom, pwd=mot_de_passe, roles=roles)
    return "cree"


def authentification_activee(hote, port, nom_base):
    """True si MongoDB refuse une lecture sans identifiant, False s'il l'accepte."""
    anonyme = client_pour(hote, port, nom_base)
    try:
        anonyme[nom_base]["maladies"].count_documents({})
        return False
    except OperationFailure as erreur:
        if erreur.code == CODE_NON_AUTORISE:
            return True
        raise
    finally:
        anonyme.close()


def tester_import(hote, port, nom_base, mot_de_passe):
    """Le compte d'import se connecte et peut ecrire. Renvoie True ou False."""
    client = client_pour(hote, port, nom_base, "biograph_import", mot_de_passe)
    try:
        db = client[nom_base]
        db[COLLECTION_TEST].insert_one({"test": 1})
        db.drop_collection(COLLECTION_TEST)
        return True
    except OperationFailure:
        return False
    finally:
        client.close()


def tester_lecture(hote, port, nom_base, mot_de_passe):
    """Le compte de lecture se connecte et peut lire. Renvoie True ou False."""
    client = client_pour(hote, port, nom_base, "biograph_lecture", mot_de_passe)
    try:
        client[nom_base]["maladies"].count_documents({})
        return True
    except OperationFailure:
        return False
    finally:
        client.close()


def lecture_refuse_ecriture(hote, port, nom_base, mdp_lecture, mdp_import):
    """
    Le compte de lecture essaie d'ecrire. Renvoie True si MongoDB refuse (c'est le but).
    Ce test n'a de sens que si l'authentification est activee.
    """
    client = client_pour(hote, port, nom_base, "biograph_lecture", mdp_lecture)
    try:
        client[nom_base][COLLECTION_TEST].insert_one({"test": 1})
    except OperationFailure as erreur:
        return erreur.code == CODE_NON_AUTORISE
    finally:
        client.close()
    # Ecriture acceptee par erreur : on nettoie avec le compte d'import.
    nettoyage = client_pour(hote, port, nom_base, "biograph_import", mdp_import)
    try:
        nettoyage[nom_base].drop_collection(COLLECTION_TEST)
    finally:
        nettoyage.close()
    return False


def main():
    load_dotenv(RACINE / ".env")
    uri = os.getenv("MONGO_URI")
    nom_base = os.getenv("MONGO_DB")
    if not uri or not nom_base:
        print("ERREUR : MONGO_URI et MONGO_DB doivent etre dans le fichier .env")
        sys.exit(1)

    mots, erreurs = lire_mots_de_passe()
    if erreurs:
        for e in erreurs:
            print(f"ERREUR : {e}")
        print("Ajoutez-les dans votre fichier .env (jamais dans le code, jamais sur GitHub).")
        sys.exit(1)

    hote, port = parse_uri(uri)["nodelist"][0]
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    try:
        client.admin.command("ping")
    except PyMongoError:
        print("ERREUR : impossible de joindre MongoDB. Verifiez qu'il est demarre.")
        sys.exit(1)
    print(f"Connexion OK, base : {nom_base}\n")

    ok = True
    try:
        db = client[nom_base]
        actions = {}
        for compte in COMPTES:
            actions[compte["nom"]] = creer_ou_mettre_a_jour(
                db, compte["nom"], mots[compte["nom"]], compte["role"])
    except OperationFailure as erreur:
        if erreur.code == CODE_NON_AUTORISE:
            print("ERREUR : l'authentification est deja activee et MONGO_URI n'a pas les droits.")
            print("MONGO_URI doit contenir le compte biograph_import (dbOwner).")
        else:
            print(f"ERREUR MongoDB : {erreur}")
        sys.exit(1)
    finally:
        client.close()

    try:
        import_ok = tester_import(hote, port, nom_base, mots["biograph_import"])
        lecture_ok = tester_lecture(hote, port, nom_base, mots["biograph_lecture"])
        auth = authentification_activee(hote, port, nom_base)
        refus = lecture_refuse_ecriture(
            hote, port, nom_base, mots["biograph_lecture"], mots["biograph_import"]) if auth else None
    except PyMongoError as erreur:
        print(f"ERREUR MongoDB : {erreur}")
        sys.exit(1)

    print(f"biograph_import  (dbOwner) : {actions['biograph_import']:<10} | connexion et ecriture : "
          f"{'OK' if import_ok else 'ECHEC'}")
    print(f"biograph_lecture (read)    : {actions['biograph_lecture']:<10} | connexion et lecture   : "
          f"{'OK' if lecture_ok else 'ECHEC'}")
    ok = import_ok and lecture_ok

    if auth:
        print("authentification MongoDB   : activee")
        print(f"le compte de lecture est refuse en ecriture : {'oui' if refus else 'NON'}")
        ok = ok and refus
    else:
        print("authentification MongoDB   : NON activee")
        print("  Les comptes existent, mais MongoDB accepte encore toute connexion sans identifiant.")
        print("  La lecture seule ne sera verifiee qu'apres l'activation de l'authentification.")

    print()
    if ok:
        print("COMPTES : OK")
    else:
        print("COMPTES : des problemes sont signales ci-dessus")
        sys.exit(1)


if __name__ == "__main__":
    main()