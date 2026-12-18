"""
creer_schemas.py : regles de validation ($jsonSchema) des 6 collections MongoDB

Un schema dit a MongoDB quels champs sont obligatoires, de quel type ils sont
et quelles valeurs sont permises. MongoDB REFUSE alors toute fiche qui ne
respecte pas ces regles (erreur "Document failed validation").
Les regles viennent de docs/FORMATS.md, section 4.

Le script est rejouable : il cree chaque collection si elle n'existe pas, sinon
il met a jour ses regles, sans toucher aux fiches deja presentes. Il affiche
ensuite combien de fiches existantes ne respectent pas les regles, et verifie
que des fiches invalides sont bien refusees.


"""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError, WriteError

RACINE = Path(__file__).resolve().parents[2]

# --- Valeurs fixes de FORMATS.md, section 3 ---------------------------------
CATEGORIES = [
    "neurologique", "cardiovasculaire", "respiratoire", "digestive",
    "infectieuse", "endocrinienne_metabolique", "autre",
]
CLES_CODES_EXTERNES = ["medgen", "hpo", "drugbank", "sider", "hetionet"]
GRAVITES = ["mineure", "moderee", "majeure"]
TYPES_SOURCE = ["base_de_donnees", "ontologie", "jeu_de_donnees", "synthetique"]


# --- Briques reutilisables ---------------------------------------------------
def identifiant(prefixe):
    """Un identifiant du type MAL-001 : prefixe, tiret, 3 chiffres."""
    return {"bsonType": "string", "pattern": f"^{prefixe}-[0-9]{{3}}$"}


def liste(elements, minimum=0):
    schema = {"bsonType": "array", "items": elements}
    if minimum:
        schema["minItems"] = minimum
    return schema


# Texte non vide : FORMATS.md interdit les "" (un champ sans valeur est omis).
TEXTE = {"bsonType": "string", "minLength": 1}
DATE_ISO = {"bsonType": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
ORIGINE = {"bsonType": "string", "enum": ["reel", "synthetique"]}
SOURCE_IDS = liste(identifiant("SRC"), minimum=1)  # au moins une source
CODES_EXTERNES = {
    "bsonType": "object",
    "additionalProperties": False,
    "properties": {cle: TEXTE for cle in CLES_CODES_EXTERNES},
}


def lien(champ_cible, prefixe_cible):
    """Un lien imbrique : {<champ_cible>, source_ids, origine}, les trois obligatoires."""
    return {
        "bsonType": "object",
        "required": [champ_cible, "source_ids", "origine"],
        "additionalProperties": False,
        "properties": {
            champ_cible: identifiant(prefixe_cible),
            "source_ids": SOURCE_IDS,
            "origine": ORIGINE,
        },
    }


def fiche(prefixe, champs, obligatoires, avec_source_ids=True):
    """
    Schema d'une fiche : id_metier + champs propres a la collection + champs communs
    (origine, source_ids, date_import). Un champ inconnu est refuse (faute de frappe).
    Les sources sont la seule collection sans source_ids.
    """
    proprietes = {"_id": {}, "id_metier": identifiant(prefixe)}
    proprietes.update(champs)
    proprietes["origine"] = ORIGINE
    proprietes["date_import"] = DATE_ISO
    requis = ["id_metier"] + obligatoires + ["origine", "date_import"]
    if avec_source_ids:
        proprietes["source_ids"] = SOURCE_IDS
        requis.append("source_ids")
    return {
        "bsonType": "object",
        "required": requis,
        "additionalProperties": False,
        "properties": proprietes,
    }


# --- Un schema par collection (FORMATS.md, section 4) ------------------------
SCHEMAS = {
    # 4.1
    "maladies": fiche("MAL", {
        "nom": TEXTE,
        "synonymes": liste(TEXTE),
        "description": TEXTE,
        "categories": liste({"bsonType": "string", "enum": CATEGORIES}),
        "codes_externes": CODES_EXTERNES,
        "symptomes_associes": liste(lien("symptome_id", "SYM")),
    }, obligatoires=["nom", "description"]),

    # 4.2
    "symptomes": fiche("SYM", {
        "nom": TEXTE,
        "definition": TEXTE,
        "synonymes": liste(TEXTE),
        "codes_externes": CODES_EXTERNES,
    }, obligatoires=["nom"]),

    # 4.3
    "medicaments": fiche("MED", {
        "nom": TEXTE,
        "synonymes": liste(TEXTE),
        "informations": {"bsonType": "object"},  # objet libre : c'est la partie variable
        "indications": liste(lien("maladie_id", "MAL")),
        "effets_indesirables": liste(lien("symptome_id", "SYM")),
        "substances_ids": liste(identifiant("SUB")),
        "codes_externes": CODES_EXTERNES,
    }, obligatoires=["nom"]),

    # 4.4
    "substances_actives": fiche("SUB", {
        "nom": TEXTE,
        "synonymes": liste(TEXTE),
        "codes_externes": CODES_EXTERNES,
    }, obligatoires=["nom"]),

    # 4.5
    "interactions": fiche("INT", {
        "medicament_a_id": identifiant("MED"),
        "medicament_b_id": identifiant("MED"),
        "description": TEXTE,
        "contexte": TEXTE,
        "gravite": {"bsonType": "string", "enum": GRAVITES},
    }, obligatoires=["medicament_a_id", "medicament_b_id", "description"]),

    # 4.6 : les sources n'ont pas de source_ids
    "sources": fiche("SRC", {
        "titre": TEXTE,
        "type": {"bsonType": "string", "enum": TYPES_SOURCE},
        "url": TEXTE,
        "version": TEXTE,
        "licence": TEXTE,
        "date_acces": DATE_ISO,
    }, obligatoires=["titre", "type", "licence", "date_acces"], avec_source_ids=False),
}

# Regles qu'un schema ne sait pas exprimer.
# Interactions : medicament_a_id < medicament_b_id (ordre alphabetique). Cela refuse
# aussi A = B, et l'index unique sur la paire refusera donc "A-B" et "B-A" ensemble.
REGLES_SUPPLEMENTAIRES = {
    "interactions": {"$expr": {"$lt": ["$medicament_a_id", "$medicament_b_id"]}},
}

# Fiches volontairement invalides, utilisees pour verifier que MongoDB les refuse.
FICHES_INVALIDES = {
    "maladies": [
        {"id_metier": "MAL-999", "nom": "Fiche de test invalide"},
    ],
    "symptomes": [
        {"id_metier": "SYM-999", "nom": "Fiche de test invalide"},
    ],
    "medicaments": [
        {"id_metier": "MED-999", "nom": "Fiche de test invalide"},
    ],
    "substances_actives": [
        {"id_metier": "SUB-999", "nom": "Fiche de test invalide"},
    ],
    "interactions": [
        # 1. champs obligatoires manquants
        {"id_metier": "INT-999", "medicament_a_id": "MED-001"},
        # 2. fiche complete, mais medicament_a_id > medicament_b_id
        {"id_metier": "INT-998", "medicament_a_id": "MED-012", "medicament_b_id": "MED-003",
         "description": "Test", "origine": "synthetique", "source_ids": ["SRC-001"],
         "date_import": "2026-12-18"},
    ],
    "sources": [
        # 1. champs obligatoires manquants
        {"id_metier": "SRC-999", "titre": "Fiche de test invalide"},
        # 2. fiche complete, mais avec source_ids (interdit pour une source)
        {"id_metier": "SRC-998", "titre": "Test", "type": "synthetique", "licence": "Test",
         "date_acces": "2026-12-18", "origine": "synthetique", "date_import": "2026-12-18",
         "source_ids": ["SRC-001"]},
    ],
}


def validateur(nom):
    """Le validateur MongoDB d'une collection : son schema + ses regles supplementaires."""
    regles = {"$jsonSchema": SCHEMAS[nom]}
    regles.update(REGLES_SUPPLEMENTAIRES.get(nom, {}))
    return regles


def appliquer_schema(db, nom):
    """Cree la collection ou met a jour ses regles. Renvoie 'creee' ou 'mise a jour'."""
    if nom in db.list_collection_names():
        db.command("collMod", nom, validator=validateur(nom),
                   validationLevel="strict", validationAction="error")
        return "mise a jour"
    db.create_collection(nom, validator=validateur(nom),
                         validationLevel="strict", validationAction="error")
    return "creee"


def compter_non_conformes(db, nom):
    """Nombre de fiches DEJA presentes qui ne respectent pas les regles."""
    return db[nom].count_documents({"$nor": [validateur(nom)]})


def compter_refus(db, nom):
    """Essaie d'inserer chaque fiche invalide. Renvoie (nombre refusees, nombre d'essais)."""
    essais = FICHES_INVALIDES[nom]
    refusees = 0
    for doc in essais:
        try:
            resultat = db[nom].insert_one(dict(doc))
        except WriteError as erreur:
            if erreur.code == 121:  # 121 = Document failed validation
                refusees += 1
            continue
        # Acceptee par erreur : on la retire pour ne pas polluer la base.
        db[nom].delete_one({"_id": resultat.inserted_id})
    return refusees, len(essais)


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
        for nom in SCHEMAS:
            action = appliquer_schema(db, nom)
            non_conformes = compter_non_conformes(db, nom)
            refusees, essais = compter_refus(db, nom)
            print(f"{nom:<20} regles {action:<11} | fiches non conformes : {non_conformes} | "
                  f"fiches invalides refusees : {refusees}/{essais}")
            if non_conformes or refusees != essais:
                ok = False
    except PyMongoError as erreur:
        print(f"ERREUR MongoDB : {erreur}")
        sys.exit(1)
    finally:
        client.close()

    print()
    if ok:
        print("SCHEMAS : OK")
    else:
        print("SCHEMAS : des problemes sont signales ci-dessus")
        sys.exit(1)


if __name__ == "__main__":
    main()