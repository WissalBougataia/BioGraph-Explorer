import csv
import json
import os
import re
from datetime import date

import pandas as pd

# ----------------------------------------------------------------------------
# 1. REGLAGES
# ----------------------------------------------------------------------------
FICHIER_ANNOTATIONS = "data/raw/hpo/phenotype.hpoa"
FICHIER_ONTOLOGIE = "data/raw/hpo/hp.json"
DOSSIER_SORTIE = "data/echantillon"
FICHIER_IDS = "data/ids.csv"

DATE_TELECHARGEMENT_HPO = "2026-12-16"   # jour ou vous avez telecharge les fichiers
VERSION_HPO_PAR_DEFAUT = "2026-12-09"    # lue automatiquement dans le fichier si possible
AUJOURDHUI = date.today().isoformat()
NB_SYMPTOMES = 5                         # symptomes gardes par maladie

SRC_SYNTH = "SRC-001"   # reserve par FORMATS.md : donnees synthetiques de l'equipe
SRC_HPO = "SRC-003"     # HPO (comme dans les exemples de FORMATS.md)

# ----------------------------------------------------------------------------
# 2. LES 20 MALADIES (5 categories x 4) et LEURS MEDICAMENTS (2 maximum)
#    (code HPO, categorie, [(medicament, [substances actives])])
# ----------------------------------------------------------------------------
MALADIES = [
    # --- neurologique ---
    ("ORPHA:399", "neurologique", [("Xenazine", ["tetrabenazine"]), ("Austedo", ["deutetrabenazine"])]),
    ("ORPHA:589", "neurologique", [("Mestinon", ["pyridostigmine"]), ("Vyvgart", ["efgartigimod"])]),
    ("OMIM:310200", "neurologique", [("Emflaza", ["deflazacort"]), ("Exondys 51", ["eteplirsen"])]),
    ("ORPHA:805", "neurologique", [("Afinitor", ["everolimus"]), ("Sabril", ["vigabatrin"])]),
    # --- endocrinienne_metabolique ---
    ("OMIM:261600", "endocrinienne_metabolique", [("Kuvan", ["sapropterin"]), ("Palynziq", ["pegvaliase"])]),
    ("OMIM:277900", "endocrinienne_metabolique", [("Cuprimine", ["penicillamine"]), ("Syprine", ["trientine"])]),
    ("ORPHA:355", "endocrinienne_metabolique", [("Cerezyme", ["imiglucerase"]), ("Cerdelga", ["eliglustat"])]),
    ("OMIM:301500", "endocrinienne_metabolique", [("Fabrazyme", ["agalsidase beta"]), ("Galafold", ["migalastat"])]),
    # --- autre ---
    ("OMIM:603903", "autre", [("Droxia", ["hydroxyurea"]), ("Endari", ["L-glutamine"])]),
    ("ORPHA:98878", "autre", [("Hemlibra", ["emicizumab"]), ("DDAVP", ["desmopressin"])]),
    ("ORPHA:231214", "autre", [("Reblozyl", ["luspatercept"]), ("Exjade", ["deferasirox"])]),
    ("OMIM:100800", "autre", [("Voxzogo", ["vosoritide"])]),
    # --- respiratoire ---
    ("OMIM:219700", "respiratoire", [("Kalydeco", ["ivacaftor"]),
                                     ("Trikafta", ["elexacaftor", "tezacaftor", "ivacaftor"])]),
    ("ORPHA:60", "respiratoire", [("Prolastin-C", ["alpha1-proteinase inhibitor"]),
                                  ("Zemaira", ["alpha1-proteinase inhibitor"])]),
    ("ORPHA:2032", "respiratoire", [("Esbriet", ["pirfenidone"]), ("Ofev", ["nintedanib"])]),
    ("ORPHA:244", "respiratoire", []),
    # --- cardiovasculaire ---
    ("OMIM:154700", "cardiovasculaire", []),
    ("ORPHA:70591", "cardiovasculaire", [("Adempas", ["riociguat"])]),
    ("ORPHA:391665", "cardiovasculaire", [("Evkeeza", ["evinacumab"]), ("Juxtapid", ["lomitapide"])]),
    ("ORPHA:101016", "cardiovasculaire", []),
]

# Effets indesirables de TEST (nom du symptome dans l'ontologie HPO, en anglais).
# Ils servent a creer la chaine  maladie -> symptome <- medicament -> substance.
EFFETS = {
    "Xenazine": ["Depression"],
    "Droxia": ["Neutropenia"],
    "Kalydeco": ["Headache"],
    "Trikafta": ["Headache", "Diarrhea"],
    "Esbriet": ["Nausea"],
    "Ofev": ["Diarrhea", "Nausea"],
    "Mestinon": ["Diarrhea"],
    "Sabril": ["Visual field defect"],
}

# Interactions de TEST (description neutre, aucune affirmation medicale).
PAIRES_INTERACTIONS = [
    ("Kalydeco", "Trikafta"), ("Xenazine", "Austedo"), ("Prolastin-C", "Zemaira"),
    ("Esbriet", "Ofev"), ("Mestinon", "Vyvgart"), ("Cerezyme", "Cerdelga"),
    ("Fabrazyme", "Galafold"), ("Cuprimine", "Syprine"), ("Droxia", "Endari"),
    ("Hemlibra", "DDAVP"),
]

# ----------------------------------------------------------------------------
# 3. OUTILS
# ----------------------------------------------------------------------------
FORMAT_ID = re.compile(r"^(MAL|SYM|MED|SUB|INT|SRC)-[0-9]{3}$")

# Termes de frequence HPO (valeurs approximatives, servent seulement a trier)
FREQ_HPO = {"HP:0040280": 1.0, "HP:0040281": 0.9, "HP:0040282": 0.55,
            "HP:0040283": 0.15, "HP:0040284": 0.02}


def score_frequence(texte):
    """Transforme la colonne 'frequency' en nombre entre 0 et 1 (0 si inconnu)."""
    if texte in FREQ_HPO:
        return FREQ_HPO[texte]
    try:
        if "/" in texte:
            a, b = texte.split("/")
            return int(a) / int(b)
        if texte.endswith("%"):
            return float(texte[:-1]) / 100
    except (ValueError, ZeroDivisionError):
        pass
    return 0.0


def lire_version_hpo():
    try:
        with open(FICHIER_ANNOTATIONS, encoding="utf-8") as f:
            for ligne in f:
                if not ligne.startswith("#"):
                    break
                if ligne.startswith("#version:"):
                    return ligne.split(":", 1)[1].strip()
    except OSError:
        pass
    return VERSION_HPO_PAR_DEFAUT


def charger_ids():
    ids = {}
    if os.path.exists(FICHIER_IDS):
        with open(FICHIER_IDS, encoding="utf-8", newline="") as f:
            for ligne in csv.DictReader(f):
                ids[ligne["code_externe"]] = ligne["id_metier"]
    return ids


IDS = charger_ids()


def id_pour(code_externe, prefixe):
    """Donne l'identifiant d'un element ; en cree un nouveau s'il n'existe pas encore."""
    if code_externe not in IDS:
        numeros = [int(v.split("-")[1]) for v in IDS.values() if v.startswith(prefixe + "-")]
        IDS[code_externe] = "%s-%03d" % (prefixe, max(numeros, default=0) + 1)
    return IDS[code_externe]


def lien(cle, cible, source, origine):
    return {cle: cible, "source_ids": [source], "origine": origine}


def ecrire_json(nom, documents):
    os.makedirs(DOSSIER_SORTIE, exist_ok=True)
    chemin = os.path.join(DOSSIER_SORTIE, nom)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)
    print("  ecrit :", chemin, "(%d documents)" % len(documents))


# ----------------------------------------------------------------------------
# 4. PROGRAMME PRINCIPAL
# ----------------------------------------------------------------------------
def main():
    # --- lecture des annotations maladie -> symptome ---
    annotations = pd.read_csv(FICHIER_ANNOTATIONS, sep="\t", comment="#", dtype=str).fillna("")
    valides = annotations[
        (annotations["aspect"] == "P")
        & (annotations["qualifier"] != "NOT")
        & (~annotations["frequency"].str.startswith("0/"))
    ]
    version_hpo = lire_version_hpo()

    # --- lecture de l'ontologie (noms des symptomes) ---
    noeuds = json.load(open(FICHIER_ONTOLOGIE, encoding="utf-8"))["graphs"][0]["nodes"]
    symptomes_hpo = {}
    code_par_nom = {}
    for n in noeuds:
        meta = n.get("meta", {})
        if "/HP_" in n["id"] and not meta.get("deprecated"):
            code = n["id"].split("/")[-1].replace("_", ":")
            nom = n.get("lbl", "")
            symptomes_hpo[code] = {
                "nom": nom,
                "definition": meta.get("definition", {}).get("val", ""),
                "synonymes": [s["val"] for s in meta.get("synonyms", [])],
            }
            code_par_nom.setdefault(nom.lower(), code)

    # --- les maladies demandees existent-elles ? ---
    noms_maladies = {}
    manquantes = []
    for code, _, _ in MALADIES:
        lignes = annotations[annotations["database_id"] == code]
        if lignes.empty:
            manquantes.append(code)
        else:
            noms_maladies[code] = lignes["disease_name"].iloc[0]
    if manquantes:
        print("ERREUR : maladies introuvables dans phenotype.hpoa :", manquantes)
        return

    # --- symptomes cibles des effets indesirables (cherches par leur nom) ---
    codes_effets = {}
    for nom_med, noms in EFFETS.items():
        for nom_symptome in noms:
            code = code_par_nom.get(nom_symptome.lower())
            if code is None:
                print("Attention : symptome introuvable dans hp.json :", nom_symptome)
            else:
                codes_effets[nom_symptome] = code
    cibles = set(codes_effets.values())

    # --- choix des 5 symptomes de chaque maladie ---
    v = valides[valides["database_id"].isin([m[0] for m in MALADIES])]
    partage = v.groupby("hpo_id")["database_id"].nunique()
    choisis = {}
    for code, _, _ in MALADIES:
        l = v[v["database_id"] == code].copy()
        l = l[l["hpo_id"].isin(symptomes_hpo)]
        l["partage"] = l["hpo_id"].map(partage)
        l["cible"] = l["hpo_id"].isin(cibles).astype(int)
        l["freq"] = l["frequency"].map(score_frequence)
        l = l.sort_values(["cible", "partage", "freq", "hpo_id"], ascending=[False, False, False, True])
        l = l.drop_duplicates("hpo_id")
        choisis[code] = list(l["hpo_id"].head(NB_SYMPTOMES))

    # --- identifiants (dans un ordre stable) ---
    ordre_symptomes = []
    for code, _, _ in MALADIES:
        for h in choisis[code]:
            if h not in ordre_symptomes:
                ordre_symptomes.append(h)
    for code in sorted(cibles):
        if code not in ordre_symptomes:
            ordre_symptomes.append(code)

    id_maladie = {c: id_pour(c, "MAL") for c, _, _ in MALADIES}
    id_symptome = {h: id_pour(h, "SYM") for h in ordre_symptomes}

    medicaments = []      # (nom, maladie_code, [substances])
    for code, _, meds in MALADIES:
        for nom, subs in meds:
            medicaments.append((nom, code, subs))
    id_medicament = {nom: id_pour("synthetique:medicament:" + nom, "MED") for nom, _, _ in medicaments}
    toutes_subs = []
    for _, _, subs in medicaments:
        for s in subs:
            if s not in toutes_subs:
                toutes_subs.append(s)
    id_substance = {s: id_pour("synthetique:substance:" + s, "SUB") for s in toutes_subs}

    # --- documents ---
    docs_maladies = []
    for code, categorie, meds in MALADIES:
        nom = noms_maladies[code]
        docs_maladies.append({
            "id_metier": id_maladie[code],
            "nom": nom,
            "description": "Description provisoire de l'echantillon (a remplacer par une source) : %s." % nom,
            "categories": [categorie],
            "codes_externes": {"hpo": code},
            "symptomes_associes": [lien("symptome_id", id_symptome[h], SRC_HPO, "reel") for h in choisis[code]],
            "origine": "reel",
            "source_ids": [SRC_SYNTH, SRC_HPO],
            "date_import": AUJOURDHUI,
        })

    docs_symptomes = []
    for h in ordre_symptomes:
        info = symptomes_hpo[h]
        d = {"id_metier": id_symptome[h], "nom": info["nom"]}
        if info["definition"]:
            d["definition"] = info["definition"]
        if info["synonymes"]:
            d["synonymes"] = info["synonymes"]
        d["codes_externes"] = {"hpo": h}
        d.update({"origine": "reel", "source_ids": [SRC_HPO], "date_import": AUJOURDHUI})
        docs_symptomes.append(d)

    docs_substances = [{
        "id_metier": id_substance[s], "nom": s,
        "origine": "synthetique", "source_ids": [SRC_SYNTH], "date_import": AUJOURDHUI,
    } for s in toutes_subs]

    docs_medicaments = []
    for nom, code_maladie, subs in medicaments:
        d = {
            "id_metier": id_medicament[nom],
            "nom": nom,
            "indications": [lien("maladie_id", id_maladie[code_maladie], SRC_SYNTH, "synthetique")],
        }
        effets = [lien("symptome_id", id_symptome[codes_effets[s]], SRC_SYNTH, "synthetique")
                  for s in EFFETS.get(nom, []) if s in codes_effets]
        if effets:
            d["effets_indesirables"] = effets
        d["substances_ids"] = [id_substance[s] for s in subs]
        d.update({"origine": "synthetique", "source_ids": [SRC_SYNTH], "date_import": AUJOURDHUI})
        docs_medicaments.append(d)

    docs_interactions = []
    for a, b in PAIRES_INTERACTIONS:
        if a not in id_medicament or b not in id_medicament:
            continue
        ia, ib = sorted([id_medicament[a], id_medicament[b]])      # A inferieur a B
        docs_interactions.append({
            "id_metier": id_pour("synthetique:interaction:%s|%s" % (a, b), "INT"),
            "medicament_a_id": ia,
            "medicament_b_id": ib,
            "description": "Interaction fictive de test (aucune valeur medicale).",
            "origine": "synthetique",
            "source_ids": [SRC_SYNTH],
            "date_import": AUJOURDHUI,
        })

    docs_sources = [
        {"id_metier": SRC_SYNTH, "titre": "Données synthétiques de l'équipe", "type": "synthetique",
         "licence": "Usage pédagogique interne", "date_acces": AUJOURDHUI,
         "origine": "synthetique", "date_import": AUJOURDHUI},
        {"id_metier": SRC_HPO, "titre": "Human Phenotype Ontology (annotations et ontologie)",
         "type": "ontologie", "url": "https://hpo.jax.org", "version": version_hpo,
         "licence": "Libre d'usage ; citer le consortium HPO, indiquer la version et la date, "
                    "ne pas modifier le contenu (https://hpo.jax.org/app/license)",
         "date_acces": DATE_TELECHARGEMENT_HPO, "origine": "reel", "date_import": AUJOURDHUI},
    ]

    # --- verification de l'echantillon ---
    erreurs = verifier(docs_maladies, docs_symptomes, docs_medicaments,
                       docs_substances, docs_interactions, docs_sources)

    # --- ecriture ---
    print("\nEcriture des fichiers :")
    ecrire_json("maladies.json", docs_maladies)
    ecrire_json("symptomes.json", docs_symptomes)
    ecrire_json("medicaments.json", docs_medicaments)
    ecrire_json("substances_actives.json", docs_substances)
    ecrire_json("interactions.json", docs_interactions)
    ecrire_json("sources.json", docs_sources)
    os.makedirs(os.path.dirname(FICHIER_IDS), exist_ok=True)
    with open(FICHIER_IDS, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["code_externe", "id_metier"])
        for code, ident in sorted(IDS.items(), key=lambda x: x[1]):
            w.writerow([code, ident])
    print("  ecrit :", FICHIER_IDS, "(%d lignes)" % len(IDS))

    # --- bilan ---
    print("\nBILAN")
    print("  maladies :", len(docs_maladies), "| symptomes :", len(docs_symptomes),
          "| medicaments :", len(docs_medicaments), "| substances :", len(docs_substances),
          "| interactions :", len(docs_interactions), "| sources :", len(docs_sources))
    print("  liens maladie-symptome :", sum(len(d["symptomes_associes"]) for d in docs_maladies))
    chaines = trouver_chaines(docs_maladies, docs_symptomes, docs_medicaments,
                              docs_substances, docs_interactions)
    print("  chaines completes (maladie -> symptome <- medicament -> substance + interaction) :", len(chaines))
    for c in chaines[:5]:
        print("   ", c)
    if not chaines:
        print("  ATTENTION : aucune chaine complete, a signaler.")
    print("\nVERIFICATION :", "OK, aucune erreur" if not erreurs else "%d erreur(s)" % len(erreurs))
    for e in erreurs:
        print("  -", e)


def verifier(maladies, symptomes, medicaments, substances, interactions, sources):
    erreurs = []
    ensembles = {}
    ids_sources = {x["id_metier"] for x in sources}
    for nom, docs in [("maladies", maladies), ("symptomes", symptomes), ("medicaments", medicaments),
                      ("substances_actives", substances), ("interactions", interactions),
                      ("sources", sources)]:
        ids = [d["id_metier"] for d in docs]
        if len(ids) != len(set(ids)):
            erreurs.append("%s : identifiants en double" % nom)
        for i in ids:
            if not FORMAT_ID.match(i):
                erreurs.append("%s : identifiant mal forme %s" % (nom, i))
        ensembles[nom] = set(ids)
        for d in docs:
            if d.get("origine") not in ("reel", "synthetique"):
                erreurs.append("%s %s : origine invalide" % (nom, d["id_metier"]))
            if nom != "sources":
                for s in d.get("source_ids", []):
                    if s not in ids_sources:
                        erreurs.append("%s %s : source inexistante %s" % (nom, d["id_metier"], s))
                if not d.get("source_ids"):
                    erreurs.append("%s %s : source_ids vide" % (nom, d["id_metier"]))
    for d in maladies:
        for l in d.get("symptomes_associes", []):
            if l["symptome_id"] not in ensembles["symptomes"]:
                erreurs.append("%s : symptome inexistant %s" % (d["id_metier"], l["symptome_id"]))
    for d in medicaments:
        for l in d.get("indications", []):
            if l["maladie_id"] not in ensembles["maladies"]:
                erreurs.append("%s : maladie inexistante %s" % (d["id_metier"], l["maladie_id"]))
        for l in d.get("effets_indesirables", []):
            if l["symptome_id"] not in ensembles["symptomes"]:
                erreurs.append("%s : symptome inexistant %s" % (d["id_metier"], l["symptome_id"]))
        for s in d.get("substances_ids", []):
            if s not in ensembles["substances_actives"]:
                erreurs.append("%s : substance inexistante %s" % (d["id_metier"], s))
    for d in interactions:
        for cle in ("medicament_a_id", "medicament_b_id"):
            if d[cle] not in ensembles["medicaments"]:
                erreurs.append("%s : medicament inexistant %s" % (d["id_metier"], d[cle]))
        if not d["medicament_a_id"] < d["medicament_b_id"]:
            erreurs.append("%s : medicament_a_id doit etre inferieur a medicament_b_id" % d["id_metier"])
    return erreurs


def trouver_chaines(maladies, symptomes, medicaments, substances, interactions):
    nom_symptome = {d["id_metier"]: d["nom"] for d in symptomes}
    nom_substance = {d["id_metier"]: d["nom"] for d in substances}
    avec_interaction = set()
    for d in interactions:
        avec_interaction.update([d["medicament_a_id"], d["medicament_b_id"]])
    chaines = []
    for med in medicaments:
        if med["id_metier"] not in avec_interaction:
            continue
        for e in med.get("effets_indesirables", []):
            for mal in maladies:
                if any(l["symptome_id"] == e["symptome_id"] for l in mal["symptomes_associes"]):
                    subs = ", ".join(nom_substance[s] for s in med["substances_ids"])
                    chaines.append("%s %s -> %s %s <- %s %s -> %s (interaction presente)" % (
                        mal["id_metier"], mal["nom"], e["symptome_id"], nom_symptome[e["symptome_id"]],
                        med["id_metier"], med["nom"], subs))
    return chaines


if __name__ == "__main__":
    main()