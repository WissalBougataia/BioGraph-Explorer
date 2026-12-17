from fastapi import FastAPI

app = FastAPI(
    title="BioGraph Explorer",
    description="Outil pédagogique, aucun diagnostic médical.",
)


@app.get("/api/stats")
def stats():
    # Valeurs de test : elles seront remplacées par les vraies à partir de J3.
    return {
        "maladies": 0,
        "symptomes": 0,
        "medicaments": 0,
        "interactions": 0,
        "sources": 0,
        "avertissement": "Outil pédagogique, aucun diagnostic médical.",
    }