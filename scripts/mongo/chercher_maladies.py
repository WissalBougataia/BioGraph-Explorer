import pandas as pd

a = pd.read_csv("data/raw/hpo/phenotype.hpoa", sep="\t", comment="#", dtype=str).fillna("")
v = a[(a["aspect"] == "P") & (a["qualifier"] != "NOT") & (~a["frequency"].str.startswith("0/"))]
nb = v.groupby(["database_id", "disease_name"]).size().reset_index(name="nb_symptomes")

mots = ["alpha-1", "ciliary dyskinesia", "pulmonary arterial hypertension",
        "pulmonary fibrosis", "bronchiectasis",
        "hypertrophic cardiomyopathy", "dilated cardiomyopathy", "long qt",
        "hypercholesterolemia", "ehlers-danlos", "arrhythmogenic"]
for m in mots:
    r = nb[nb["disease_name"].str.lower().str.contains(m)].sort_values("nb_symptomes", ascending=False).head(3)
    print("---", m)
    print(r.to_string(index=False, header=False))