import pandas as pd, json
a = pd.read_csv("data/raw/hpo/phenotype.hpoa", sep="\t", comment="#", dtype=str).fillna("")
print(a["database_id"].str.split(":").str[0].value_counts())
p = a[(a.aspect == "P") & (a.qualifier != "NOT") & ~a.frequency.str.startswith("0/")]
print(len(a), len(p), p.database_id.nunique(), p.hpo_id.nunique())

nodes = json.load(open("data/raw/hpo/hp.json"))["graphs"][0]["nodes"]
sym = {}
for n in nodes:
    m = n.get("meta", {})
    if "/HP_" in n["id"] and not m.get("deprecated"):
        sym[n["id"].split("/")[-1].replace("_", ":")] = {
            "nom": n.get("lbl", ""),
            "definition": m.get("definition", {}).get("val", ""),
            "synonymes": [s["val"] for s in m.get("synonyms", [])]}
print(len(sym), sum(h in sym for h in p.hpo_id.unique()), "/", p.hpo_id.nunique())