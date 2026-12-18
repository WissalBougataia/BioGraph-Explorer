"""


Module d'acces a MongoDB pour l'API. Il ne fait que LIRE.
Les fonctions renvoient des dictionnaires Python au format de FORMATS.md
section 6 : P3 les transmet presque telles quelles.

Regles communes (ECHANGES.md, section 5) :
- identifiant introuvable -> la fonction renvoie None (P3 repond 404) ;
- panne de la base -> l'exception pymongo est laissee remonter (P3 repond 500) ;
- delai maximal par requete : 5 secondes (maxTimeMS) ;
- limite de resultats plafonnee a 50 ;
- requetes construites en code : jamais d'objet JSON recu tel quel, jamais de $where ;
- le parametre s'appelle type_ pour ne pas masquer le mot type de Python.

La connexion vient du fichier .env (MONGO_URI et MONGO_DB), jamais du code.
"""
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

RACINE = Path(__file__).resolve().parents[1]
load_dotenv(RACINE / ".env")

DELAI_MS = 5000
LIMITE_DEFAUT = 20
LIMITE_MAX = 50
MAX_PAR_COLLECTION = 1000  # garde-fou : nombre de fiches lues par collection

# type (dans l'API) -> collection MongoDB
COLLECTION_PAR_TYPE = {
    "maladie": "maladies",
    "symptome": "symptomes",
    "medicament": "medicaments",
    "substance": "substances_actives",
}

_base_en_cache = None


def _base():
    """Renvoie la base MongoDB. La connexion est creee une seule fois puis reutilisee."""
    global _base_en_cache
    if _base_en_cache is None:
        uri = os.getenv("MONGO_URI")
        nom_base = os.getenv("MONGO_DB")
        if not uri or not nom_base:
            raise RuntimeError("MONGO_URI et MONGO_DB doivent etre definis dans le fichier .env")
        _base_en_cache = MongoClient(uri, serverSelectionTimeoutMS=DELAI_MS)[nom_base]
    return _base_en_cache


def _verifier_type(type_, autoriser_tous=False):
    """Refuse tout type qui n'est pas dans la liste fermee (un dict, par exemple)."""
    if autoriser_tous and type_ == "tous":
        return
    if not isinstance(type_, str) or type_ not in COLLECTION_PAR_TYPE:
        raise ValueError("type inconnu")


def _borner_limite(limite):
    """Renvoie un entier entre 1 et 50."""
    if isinstance(limite, bool) or not isinstance(limite, int):
        raise ValueError("limite doit etre un entier")
    return max(1, min(limite, LIMITE_MAX))


def rechercher(q, type_="tous", limite=LIMITE_DEFAUT):
    """
    Cherche q dans le nom et les synonymes des fiches (sans tenir compte des majuscules).

    Renvoie :
      {"requete", "type", "total", "tri": "alphabetique", "resultats": [
          {"id_metier", "type", "nom", "origine", "nb_sources"} ]}
    "total" est le nombre de fiches trouvees ; "resultats" en contient au plus `limite` (50 max).
    """
    if not isinstance(q, str):
        raise ValueError("q doit etre un texte")
    q = " ".join(q.split())  # espaces en trop supprimes
    if not q:
        raise ValueError("q est vide")
    _verifier_type(type_, autoriser_tous=True)
    limite = _borner_limite(limite)

    # Le texte de l'utilisateur est echappe : il est cherche tel quel, jamais interprete.
    condition = {"$regex": re.escape(q), "$options": "i"}
    filtre = {"$or": [{"nom": condition}, {"synonymes": condition}]}
    projection = {"_id": 0, "id_metier": 1, "nom": 1, "origine": 1, "source_ids": 1}

    types = list(COLLECTION_PAR_TYPE) if type_ == "tous" else [type_]
    base = _base()
    total = 0
    trouves = []
    for t in types:
        collection = base[COLLECTION_PAR_TYPE[t]]
        total += collection.count_documents(filtre, maxTimeMS=DELAI_MS)
        curseur = collection.find(filtre, projection, max_time_ms=DELAI_MS).limit(MAX_PAR_COLLECTION)
        for doc in curseur:
            trouves.append({
                "id_metier": doc["id_metier"],
                "type": t,
                "nom": doc.get("nom", ""),
                "origine": doc.get("origine"),
                "nb_sources": len(doc.get("source_ids", [])),
            })

    trouves.sort(key=lambda r: (r["nom"].casefold(), r["id_metier"]))
    return {
        "requete": q,
        "type": type_,
        "total": total,
        "tri": "alphabetique",
        "resultats": trouves[:limite],
    }


def obtenir_fiche(type_, id_metier):
    """
    Renvoie {"type", "fiche", "sources"} ou None si l'identifiant n'existe pas.
    "fiche" est le document MongoDB tel quel, sans _id.
    "sources" liste les sources citees par la fiche : id_metier, titre, licence, url, version.
    """
    _verifier_type(type_)
    if not isinstance(id_metier, str) or not id_metier:
        raise ValueError("id_metier doit etre un texte")

    base = _base()
    fiche = base[COLLECTION_PAR_TYPE[type_]].find_one(
        {"id_metier": id_metier}, {"_id": 0}, max_time_ms=DELAI_MS
    )
    if fiche is None:
        return None

    sources = []
    ids_sources = fiche.get("source_ids", [])
    if ids_sources:
        projection = {"_id": 0, "id_metier": 1, "titre": 1, "licence": 1, "url": 1, "version": 1}
        sources = list(
            base["sources"].find({"id_metier": {"$in": ids_sources}}, projection, max_time_ms=DELAI_MS)
        )
        sources.sort(key=lambda s: s["id_metier"])

    return {"type": type_, "fiche": fiche, "sources": sources}