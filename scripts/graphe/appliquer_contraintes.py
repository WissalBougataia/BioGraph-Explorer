import os
from pathlib import Path

from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
USER = os.getenv("NEO4J_USER", "neo4j")
PASSWORD = os.getenv("NEO4J_PASSWORD")


def lire_instructions(chemin):
    texte = Path(chemin).read_text(encoding="utf-8")
    instructions = []
    for bloc in texte.split(";"):
        lignes = [l for l in bloc.splitlines() if not l.strip().startswith("//")]
        instruction = "\n".join(lignes).strip()
        if instruction:
            instructions.append(instruction)
    return instructions


def main():
    fichier = Path(__file__).parent / "01_contraintes_index.cypher"
    with GraphDatabase.driver(URI, auth=(USER, PASSWORD)) as driver:
        driver.verify_connectivity()
        with driver.session() as session:
            for instruction in lire_instructions(fichier):
                session.run(instruction).consume()
                print("OK :", instruction[:70])


if __name__ == "__main__":
    main()