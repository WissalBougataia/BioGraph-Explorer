"""Synchronisation MongoDB -> Neo4j (rejouable, sans doublons).

Usage (depuis la racine du projet) :
    python scripts/graphe/synchroniser.py          # lit MongoDB
    python scripts/graphe/synchroniser.py --json   # lit data/echantillon/*.json
"""
import argparse
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

RACINE = Path(__file__).resolve().parents[2]
URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
USER = os.getenv("NEO4J_USER", "neo4j")
PASSWORD = os.getenv("NEO4J_PASSWORD")

COLLECTIONS = ["maladies", "symptomes", "medicaments",
               "substances_actives", "interactions", "sources"]

# collection -> (label Neo4j, propriétés gardées)
NOEUDS = {
    "maladies": ("Maladie", ["nom", "categories", "origine"]),
    "symptomes": ("Symptome", ["nom", "origine"]),
    "medicaments": ("Medicament", ["nom", "origine"]),
    "substances_actives": ("SubstanceActive", ["nom", "origine"]),
    "sources": ("Source", ["titre", "type", "licence"]),
}


# ---------- lecture ----------
def lire_json():
    data = {}
    for col in COLLECTIONS:
        chemin = RACINE / "data" / "echantillon" / f"{col}.json"
        data[col] = json.loads(chemin.read_text(encoding="utf-8"))
    return data


def lire_mongo():
    from pymongo import MongoClient
    uri = os.getenv("MONGO_URI_LECTURE") or os.getenv("MONGO_URI")
    base = os.getenv("MONGO_DB", "biograph")
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    db = client[base]
    return {col: list(db[col].find({}, {"_id": 0})) for col in COLLECTIONS}


# ---------- préparation (pure : testable sans base) ----------
def preparer(data):
    ids = {col: {d["id_metier"] for d in data[col]} for col in COLLECTIONS}
    introuvables = []

    def ref(col, doc_id, champ, cible, col_cible):
        if cible in ids[col_cible]:
            return True
        introuvables.append(
            f"REFERENCE INTROUVABLE : {col}.{doc_id} -> {champ} -> {cible}")
        return False

    def verifier_sources(col, doc_id, champ, source_ids):
        for s in source_ids:
            ref(col, doc_id, champ, s, "sources")

    noeuds = []
    for col, (label, props) in NOEUDS.items():
        rows = [{"id_metier": d["id_metier"],
                 "props": {p: d[p] for p in props if p in d}}
                for d in data[col]]
        noeuds.append((label, rows))

    relations = []  # dicts: type, de, vers, rows, oriente

    def lien(type_, de, vers, oriente=True):
        rel = {"type": type_, "de": de, "vers": vers, "rows": [],
               "oriente": oriente}
        relations.append(rel)
        return rel["rows"]

    # ASSOCIEE_A
    rows = lien("ASSOCIEE_A", "Maladie", "Symptome")
    for m in data["maladies"]:
        for l in m.get("symptomes_associes", []):
            verifier_sources("maladies", m["id_metier"],
                             "symptomes_associes.source_ids", l.get("source_ids", []))
            if ref("maladies", m["id_metier"], "symptomes_associes",
                   l["symptome_id"], "symptomes"):
                rows.append({"de": m["id_metier"], "vers": l["symptome_id"],
                             "props": {"source_ids": l.get("source_ids", []),
                                       "origine": l.get("origine")}})

    # INDIQUE_POUR, PROVOQUE_EFFET, CONTIENT
    r_ind = lien("INDIQUE_POUR", "Medicament", "Maladie")
    r_eff = lien("PROVOQUE_EFFET", "Medicament", "Symptome")
    r_con = lien("CONTIENT", "Medicament", "SubstanceActive")
    for med in data["medicaments"]:
        mid = med["id_metier"]
        for l in med.get("indications", []):
            verifier_sources("medicaments", mid, "indications.source_ids",
                             l.get("source_ids", []))
            if ref("medicaments", mid, "indications", l["maladie_id"], "maladies"):
                r_ind.append({"de": mid, "vers": l["maladie_id"],
                              "props": {"source_ids": l.get("source_ids", []),
                                        "origine": l.get("origine")}})
        for l in med.get("effets_indesirables", []):
            verifier_sources("medicaments", mid, "effets_indesirables.source_ids",
                             l.get("source_ids", []))
            if ref("medicaments", mid, "effets_indesirables",
                   l["symptome_id"], "symptomes"):
                r_eff.append({"de": mid, "vers": l["symptome_id"],
                              "props": {"source_ids": l.get("source_ids", []),
                                        "origine": l.get("origine")}})
        for sid in med.get("substances_ids", []):
            if ref("medicaments", mid, "substances_ids", sid, "substances_actives"):
                r_con.append({"de": mid, "vers": sid,
                              "props": {"source_ids": med.get("source_ids", []),
                                        "origine": med.get("origine")}})

    # INTERAGIT_AVEC (sans sens)
    r_int = lien("INTERAGIT_AVEC", "Medicament", "Medicament", oriente=False)
    for it in data["interactions"]:
        iid = it["id_metier"]
        verifier_sources("interactions", iid, "source_ids", it.get("source_ids", []))
        ok_a = ref("interactions", iid, "medicament_a_id",
                   it["medicament_a_id"], "medicaments")
        ok_b = ref("interactions", iid, "medicament_b_id",
                   it["medicament_b_id"], "medicaments")
        if ok_a and ok_b:
            props = {"source_ids": it.get("source_ids", []),
                     "origine": it.get("origine"), "interaction_id": iid}
            if "gravite" in it:
                props["gravite"] = it["gravite"]
            r_int.append({"de": it["medicament_a_id"],
                          "vers": it["medicament_b_id"], "props": props})

    # SOUTENU_PAR
    for col in ["maladies", "symptomes", "medicaments", "substances_actives"]:
        label = NOEUDS[col][0]
        rows = lien("SOUTENU_PAR", label, "Source")
        for d in data[col]:
            for s in d.get("source_ids", []):
                if ref(col, d["id_metier"], "source_ids", s, "sources"):
                    rows.append({"de": d["id_metier"], "vers": s, "props": {}})

    return noeuds, relations, introuvables


# ---------- écriture dans Neo4j ----------
def ecrire(session, noeuds, relations):
    # 1) les nœuds d'abord (labels fixes écrits dans le code, valeurs en paramètres)
    for label, rows in noeuds:
        session.run(
            f"UNWIND $rows AS row "
            f"MERGE (n:{label} {{id_metier: row.id_metier}}) "
            f"SET n += row.props",
            rows=rows).consume()
    # 2) puis les relations
    for rel in relations:
        if not rel["rows"]:
            continue
        fleche = "->" if rel["oriente"] else "-"
        session.run(
            f"UNWIND $rows AS row "
            f"MATCH (a:{rel['de']} {{id_metier: row.de}}) "
            f"MATCH (b:{rel['vers']} {{id_metier: row.vers}}) "
            f"MERGE (a)-[r:{rel['type']}]{fleche}(b) "
            f"SET r += row.props",
            rows=rel["rows"]).consume()


def comptages(session):
    n = session.run("MATCH (n) RETURN labels(n)[0] AS t, count(*) AS c ORDER BY t")
    r = session.run("MATCH ()-[r]->() RETURN type(r) AS t, count(*) AS c ORDER BY t")
    return ({x["t"]: x["c"] for x in n}, {x["t"]: x["c"] for x in r})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true",
                        help="lire data/echantillon au lieu de MongoDB")
    args = parser.parse_args()

    data = lire_json() if args.json else lire_mongo()
    print("Source des données :", "fichiers JSON" if args.json else "MongoDB")
    for col in COLLECTIONS:
        print(f"  {col}: {len(data[col])} documents")

    noeuds, relations, introuvables = preparer(data)

    with GraphDatabase.driver(URI, auth=(USER, PASSWORD)) as driver:
        driver.verify_connectivity()
        with driver.session() as session:
            ecrire(session, noeuds, relations)
            n, r = comptages(session)

    print("\n=== COMPTAGES ===")
    print("Noeuds :", n)
    print("Relations :", r)
    print(f"\n=== REFERENCES INTROUVABLES ({len(introuvables)}) ===")
    for ligne in introuvables:
        print(ligne)


if __name__ == "__main__":
    main()