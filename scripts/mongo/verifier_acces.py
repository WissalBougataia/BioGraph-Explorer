"""

Verifie, sur la base MongoDB deja remplie par importer_echantillon.py, que
rechercher() et obtenir_fiche() respectent FORMATS.md section 6.

"""
import json
import sys
from pathlib import Path

from pymongo.errors import PyMongoError

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from backend import acces_mongo as acces  # noqa: E402

erreurs = []


def verifier(condition, message):
    print(("  OK      " if condition else "  ERREUR  ") + message)
    if not condition:
        erreurs.append(message)


def doit_refuser(appel, message):
    try:
        appel()
    except ValueError:
        verifier(True, message)
    else:
        verifier(False, message)


def main():
    print("rechercher")
    r = acces.rechercher("disease", "tous", 20)
    verifier(set(r) == {"requete", "type", "total", "tri", "resultats"},
             "les 5 champs : requete, type, total, tri, resultats")
    verifier(r["tri"] == "alphabetique", "tri vaut alphabetique")
    verifier(r["total"] >= 1 and len(r["resultats"]) >= 1, "au moins un resultat pour 'disease'")
    verifier(all(set(x) == {"id_metier", "type", "nom", "origine", "nb_sources"} for x in r["resultats"]),
             "chaque resultat : id_metier, type, nom, origine, nb_sources")
    noms = [x["nom"].casefold() for x in r["resultats"]]
    verifier(noms == sorted(noms), "resultats en ordre alphabetique")
    verifier(all(x["nb_sources"] >= 1 for x in r["resultats"]), "chaque resultat a au moins une source")

    r_maj = acces.rechercher("DISEASE", "tous", 20)
    verifier(r_maj["total"] == r["total"], "majuscules et minuscules donnent le meme total")

    r_mal = acces.rechercher("disease", "maladie", 20)
    verifier(all(x["type"] == "maladie" for x in r_mal["resultats"]), "le filtre type=maladie ne renvoie que des maladies")

    r_gros = acces.rechercher("e", "tous", 1000)
    verifier(len(r_gros["resultats"]) <= 50, "limite plafonnee a 50")
    r_petit = acces.rechercher("e", "tous", 2)
    verifier(len(r_petit["resultats"]) <= 2 and r_petit["total"] == r_gros["total"],
             "limite=2 : 2 resultats au plus, total inchange")

    print("obtenir_fiche")
    id_test = r_mal["resultats"][0]["id_metier"] if r_mal["resultats"] else "MAL-001"
    f = acces.obtenir_fiche("maladie", id_test)
    verifier(f is not None and set(f) == {"type", "fiche", "sources"}, "structure : type, fiche, sources")
    if f:
        verifier("_id" not in f["fiche"], "la fiche ne contient pas _id")
        verifier(f["fiche"]["id_metier"] == id_test, "la fiche est bien celle demandee")
        ids_fiche = set(f["fiche"].get("source_ids", []))
        ids_sources = {s["id_metier"] for s in f["sources"]}
        verifier(len(ids_sources) >= 1 and ids_sources <= ids_fiche, "les sources renvoyees sont celles de la fiche")
    verifier(acces.obtenir_fiche("maladie", "MAL-999") is None, "identifiant inconnu : None")

    print("securite")
    doit_refuser(lambda: acces.rechercher({"$ne": ""}), "q sous forme d'objet est refuse")
    doit_refuser(lambda: acces.obtenir_fiche("maladie", {"$ne": None}), "id_metier sous forme d'objet est refuse")
    doit_refuser(lambda: acces.rechercher("test", "inconnu"), "type inconnu est refuse")
    r_spec = acces.rechercher(".*", "tous", 20)
    verifier(r_spec["total"] == 0, "'.*' est cherche comme du texte, pas comme une expression")

    print("\nExemple (rechercher('disease', 'tous', 3)) :")
    print(json.dumps(acces.rechercher("disease", "tous", 3), indent=2, ensure_ascii=False))

    print()
    if erreurs:
        print(f"VERIFICATION : {len(erreurs)} erreur(s)")
        sys.exit(1)
    print("VERIFICATION : OK")


if __name__ == "__main__":
    try:
        main()
    except PyMongoError:
        print("ERREUR : MongoDB ne repond pas. Docker Desktop est-il ouvert ? (docker compose up -d)")
        sys.exit(1)