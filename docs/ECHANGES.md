# ECHANGES.md — Qui envoie quoi à qui

> Outil pédagogique, aucun diagnostic médical.

Ce fichier complète `FORMATS.md` (qui décrit **la forme des données**). Ici, on décrit **les échanges entre P1, P2 et P3** : ce que chacun envoie, ce que les autres doivent recevoir, quand, et comment vérifier que c'est bien reçu. Il se place dans `docs/ECHANGES.md`.

- **P1** : données, MongoDB, ML
- **P2** : Neo4j et algorithmes
- **P3** : application (API, pages, Docker, README)

Les jours (J1 à J10) sont ceux du planning de 10 jours.

---

## 1. Vue d'ensemble : ce que chacun reçoit

| Personne | Reçoit de P1 | Reçoit de P2 | Reçoit de P3 |
|---|---|---|---|
| **P1** | — | Modèle du graphe (E12, J1) ; rapport de synchronisation (E13, J2–J3 puis au fil) | Dépôt, Docker, socle API (E1–E3, J1) ; gabarit de pages (E4, J3) ; retours d'intégration (E5, J7–J9) |
| **P2** | Échantillon (E6, J1 soir) ; script d'import (E7, J2) ; données complètes et comptes (E9, J3) ; données corrigées (E10, au fil) | — | Dépôt, Docker, socle API (E1–E3, J1) ; retours d'intégration (E5, J7–J9) |
| **P3** | Échantillon et script (E6–E7, J1–J2) ; module MongoDB (E8, fin J2 puis J4) ; données complètes (E9, J3) ; routes et pages Tableau de bord, Sources, Qualité, ML (E11, J4–J8) | Modèle du graphe (E12, J1) ; module Neo4j (E14, J4, J5 puis J8) | — |

**Règle d'or :** celui qui reçoit **ne corrige pas** le travail de l'autre. Il écrit précisément ce qui ne va pas (champ, valeur attendue, valeur reçue) à celui qui l'a envoyé, qui corrige avant le point du lendemain matin.

---

## 2. Calendrier des échanges

| Jour | Échange |
|---|---|
| **J1 matin** | **E0** FORMATS validé (tous) · **E1** dépôt et structure (P3) · **E2** Docker (P3, avant midi) · **E3** socle API et `.env.example` (P3) |
| **J1 soir** | **E6** échantillon (P1) · **E12** modèle du graphe (P2) |
| **J2** | **E7** script d'import de l'échantillon (P1, matin) · **E8** module MongoDB v1 (P1, fin de journée) · **E13** premier rapport de synchronisation sur l'échantillon (P2) |
| **J3** | **E9** données complètes et comptes (P1) · **E13** rapport de synchronisation sur les données complètes (P2) · **E4** gabarit de pages (P3) |
| **J4** | **E8** `lister_interactions` (P1) · **E14** `voisins` et `graphe` (P2, matin) · **E11** route et page Tableau de bord (P1) |
| **J5** | **E14** `chemin` (P2, fin de journée) · **E11** route et page Sources (P1) |
| **J6** | **E11** page Qualité (P1) |
| **J7–J8** | **E14** communautés et PageRank (P2) · **E11** route ML (P1) · **E5** retours d'intégration (P3) |
| **J9** | Correction des bugs, code gelé en fin de journée |

---

## 3. Qui possède quels fichiers

Chacun modifie **seulement ses fichiers**. C'est ce qui évite les conflits dans Git.

| Propriétaire | Fichiers et dossiers |
|---|---|
| **P1** | `data/`, `scripts/mongo/`, `scripts/ml/`, `backend/acces_mongo.py`, `backend/routes/donnees.py`, pages Tableau de bord, Sources et Qualité dans `frontend/`, `docs/requetes_mongo.md`, `docs/rapport_qualite.md`, `docs/sources_licences.md` |
| **P2** | `scripts/graphe/`, `backend/acces_neo4j.py`, `docs/modele_graphe.md`, `docs/requetes_cypher.md` |
| **P3** | `backend/main.py`, `backend/routes/recherche.py`, `backend/routes/graphe.py`, le reste de `frontend/`, `docker-compose.yml`, `.env.example`, `README.md`, `tests/`, `.github/` |
| **Partagés** | `docs/FORMATS.md` et `docs/ECHANGES.md` : toute modification se décide à trois et s'écrit dans le journal de `FORMATS.md` |

Si quelqu'un a besoin d'une modification dans un fichier d'un autre (par exemple une variable dans `.env.example`), il la **demande** au propriétaire.

---

## 4. Les échanges, un par un

### E0 — FORMATS validé (tous, J1 matin)

- **Envoi :** `docs/FORMATS.md` accepté par les trois, avec les blancs de la section 9 remplis (heure et canal du point quotidien).
- **Reçu si :** les trois ont le même fichier sur leur branche et personne n'a de doute sur le nom d'un champ.

---

### Envois de P3

**E1 — Dépôt et structure** (à P1 et P2, J1 matin)

- **Envoi :** dépôt cloné et poussé avec les dossiers de `FORMATS.md` section 8, `.gitignore`, `.env.example`, `README.md` (avec l'avertissement).
- **Reçu si :** P1 et P2 ont cloné, ont créé leur branche, et `git status` n'affiche jamais `.env`.

**E2 — Docker** (à P1 et P2, J1 avant midi)

- **Envoi :** `docker-compose.yml` qui lance MongoDB et Neo4j, ports liés à `127.0.0.1`.
- **Reçu si :** `docker compose up -d` démarre les deux bases et `http://localhost:7474` répond.
- **Si Docker ne marche pas :** prévenir immédiatement. Solution de secours : MongoDB et Neo4j Desktop installés en local.

**E3 — Socle API** (à P1 et P2, J1)

- **Envoi :** `backend/main.py` qui répond sur `/docs`, avec trois fichiers de routes **vides déjà branchés** : `routes/donnees.py` (P1), `routes/recherche.py` et `routes/graphe.py` (P3). Chaque fichier contient seulement :

```python
from fastapi import APIRouter

router = APIRouter()
```

- **Pourquoi :** P1 et P2 n'ont jamais besoin de toucher `main.py`, donc il n'y a aucun conflit.
- **`.env.example` complété** avec les variables de la section 6.
- **Reçu si :** `uvicorn backend.main:app --reload` démarre et `/docs` s'affiche.
- **Note :** la route de test `/api/stats` de P3 est remplacée par celle de P1 (E11, J4). P3 la retire alors de `main.py`.

**E4 — Gabarit de pages** (à P1, J3)

- **Envoi :** une page de base avec le menu, le style commun, l'avertissement affiché sur chaque page, et une fonction JavaScript `appelerApi(url)` qui appelle l'API et affiche proprement les erreurs (format `{"erreur": {...}}` de `FORMATS.md`).
- **Pourquoi :** les pages de P1 (J4–J6) doivent ressembler à celles de P3.
- **Reçu si :** P1 crée une page en copiant le gabarit et elle s'affiche avec le menu et l'avertissement.

**E5 — Retours d'intégration** (à P1 et P2, J7–J9)

- **Envoi :** liste des problèmes constatés, chacun avec : la route ou la page, ce qui est attendu, ce qui est reçu. Les tests `pytest` et GitHub Actions tournent.
- **Envoi aussi :** les sections du README à compléter (chacun écrit la commande pour lancer **son** script).
- **Reçu si :** chaque problème a un responsable et une correction avant le gel du code à J9.

---

### Envois de P1

**E6 — Échantillon** (à P2 et P3, J1 soir)

- **Envoi :** les fichiers de `data/echantillon/` : `maladies.json`, `symptomes.json`, `medicaments.json`, `substances_actives.json`, `interactions.json`, `sources.json`. Environ 20 fiches par type, au format de `FORMATS.md` section 4.
- **Conditions :** l'échantillon est **autonome** (chaque identifiant cité existe dedans) et contient au moins une chaîne complète maladie, symptôme, médicament, substance et interaction.
- **Reçu si :** les fichiers s'ouvrent comme des listes JSON valides, et aucune référence ne pointe vers un identifiant absent.

**E7 — Script d'import de l'échantillon** (à P2 et P3, J2 matin)

- **Envoi :** `scripts/mongo/importer_echantillon.py`, qui charge les fichiers dans MongoDB. Il est **rejouable** : il met à jour sur `id_metier`, sans doublon.
- **Reçu si :** après `python scripts/mongo/importer_echantillon.py`, chaque collection contient le bon nombre de documents, même en le lançant deux fois.

**E8 — Module d'accès MongoDB** (à P3, fin J2, puis J4)

- **Envoi :** `backend/acces_mongo.py` avec les fonctions de la section 5.1 (`rechercher` et `obtenir_fiche` en fin de J2, `lister_interactions` en fin de matinée de J4).
- **Reçu si :** P3 appelle `rechercher("migraine", "tous", 20)` et obtient exactement la structure de `FORMATS.md` section 6, y compris `tri` et `nb_sources`.
- **Même signature sur l'échantillon et sur les données complètes :** au J3, P3 ne change rien dans son code.

**E9 — Données complètes et comptes** (à P2 et P3, J3)

- **Envoi :** les 6 collections remplies aux volumes visés, les `$jsonSchema` et index actifs, le compte **lecture seule** créé, et `data/ids.csv` à jour.
- **Reçu si :**
  - P2 lance deux fois la synchronisation et obtient les **mêmes comptages** ;
  - P3 voit les vrais chiffres dans `/api/stats` ;
  - un doublon et un document invalide sont refusés (P1 le démontre).

**E10 — Données corrigées** (à P2, au fil de l'eau)

- **Envoi :** à chaque retour de P2 (E13), P1 corrige et réimporte, puis prévient P2 : « corrigé, relance ta synchronisation ».
- **Reçu si :** la liste d'erreurs de P2 diminue à chaque tour, jusqu'à zéro référence introuvable.

**E11 — Routes et pages de P1** (à P3, J4 à J8)

- **Envoi :** dans `routes/donnees.py` : `/api/stats` (J4), `/api/sources` (J5), la route Qualité (J6), `/api/ml/categorie/{id}` (J8). Dans `frontend/` : pages Tableau de bord, Sources, Qualité.
- **Reçu si :** chaque route répond avec le format de `FORMATS.md` et s'affiche dans le menu de P3.

---

### Envois de P2

**E12 — Modèle du graphe** (à P1 et P3, J1 soir)

- **Envoi :** `docs/modele_graphe.md` : nœuds, relations, propriétés, correspondance avec les champs MongoDB.
- **Reçu si :** P1 confirme que chaque champ de la colonne « Vient de » existe dans ses fiches, et P3 y trouve les types de nœuds à afficher.

**E13 — Rapport de synchronisation** (à P1, J2, J3, puis au fil de l'eau)

- **Envoi :** après chaque synchronisation, P2 envoie à P1 :
  1. les **comptages** (nœuds et relations par type) ;
  2. la liste des **références introuvables**, une par ligne, dans ce format :

```
REFERENCE INTROUVABLE : medicaments.MED-014 -> substances_ids -> SUB-099
```

- **Reçu si :** P1 peut corriger chaque ligne sans poser de question (il connaît la collection, la fiche, le champ et l'identifiant manquant).

**E14 — Module d'accès Neo4j** (à P3, J4 matin, J5 soir, puis J8)

- **Envoi :** `backend/acces_neo4j.py` avec les fonctions de la section 5.2 : `voisins` et `graphe` (J4 matin, sur l'échantillon), `chemin` (J5 soir), puis les champs `communaute` et `pagerank` dans les résultats (J8).
- **Reçu si :** P3 appelle `graphe("maladie", "MAL-001", 2)` et obtient le format de `FORMATS.md` ; l'ajout de `communaute` au J8 **ne change aucune signature**.

---

## 5. Les modules : signatures exactes

Les fonctions renvoient des **dictionnaires Python au même format que le JSON de l'API** (`FORMATS.md` section 6). P3 les transmet presque telles quelles.

**Règles communes aux deux modules :**

- P3 **valide les entrées avant** d'appeler (Pydantic). Les modules utilisent quand même **toujours** des requêtes paramétrées.
- Identifiant introuvable : la fonction renvoie `None`. P3 répond alors `404` avec le code `introuvable`.
- Panne de la base : la fonction laisse passer l'exception Python. P3 l'attrape et répond `500` avec le code `erreur_interne`, **sans détail technique**.
- Délai maximal par requête : **5 secondes** (`maxTimeMS` pour MongoDB, délai de transaction pour Neo4j).
- Le paramètre s'appelle `type_` (avec un tiret bas) pour ne pas masquer le mot `type` de Python.

### 5.1 `backend/acces_mongo.py` (P1)

```python
def statistiques() -> dict
    # {"maladies", "symptomes", "medicaments", "substances",
    #  "interactions", "sources", "origine": {"reel", "synthetique"}}
    # P3 ajoute "avertissement" dans la route.

def rechercher(q: str, type_: str = "tous", limite: int = 20) -> dict
    # {"requete", "type", "total", "tri", "resultats": [...]}

def obtenir_fiche(type_: str, id_metier: str) -> dict | None
    # {"type", "fiche", "sources"}   (fiche sans _id)

def lister_interactions(limite: int = 50) -> dict
    # {"total", "tri", "resultats": [...]}  noms des médicaments inclus

def lister_sources() -> dict
    # {"total", "tri", "resultats": [...]}

def categorie_predite(id_metier: str) -> dict | None      # J8
def qualite() -> dict                                      # J6
```

### 5.2 `backend/acces_neo4j.py` (P2)

```python
def voisins(type_: str, id_metier: str) -> dict | None
    # {"id_metier", "total", "tri", "resultats": [...]}

def graphe(type_: str, id_metier: str, profondeur: int = 2) -> dict | None
    # {"centre", "profondeur", "tronque", "limite", "noeuds", "liens"}
    # 300 nœuds maximum. Jamais de nœud Source ni de lien SOUTENU_PAR.

def chemin(de: str, vers: str) -> dict | None
    # {"de", "vers", "trouve", "longueur", "noeuds", "liens", "etapes"}
    # 4 relations maximum. Pas de chemin : "trouve": false (ce n'est pas une erreur).
    # None seulement si un des deux identifiants n'existe pas.
```

**Contenu d'une étape de `chemin`**, dans l'ordre du chemin :

```json
{
  "de": "MED-003", "vers": "SYM-014",
  "type": "PROVOQUE_EFFET", "libelle": "effet indésirable documenté",
  "sens_relation": "direct",
  "source_ids": ["SRC-004"], "origine": "reel"
}
```

`sens_relation` vaut `direct` (la relation est enregistrée de `de` vers `vers`), `inverse` (enregistrée de `vers` vers `de`) ou `non_oriente` (interaction).

**Ce que P3 ajoute :** le champ `phrase` de chaque étape, avec les modèles ci-dessous. P2 ne fabrique **aucune phrase**. Les noms et types sont retrouvés dans la liste `noeuds`.

| Relation | `direct` | `inverse` |
|---|---|---|
| `ASSOCIEE_A` | La maladie « {de} » a une association documentée avec le symptôme « {vers} ». | Le symptôme « {de} » a une association documentée avec la maladie « {vers} ». |
| `INDIQUE_POUR` | Le médicament « {de} » a une indication documentée pour la maladie « {vers} ». | La maladie « {de} » fait l'objet d'une indication documentée du médicament « {vers} ». |
| `PROVOQUE_EFFET` | Le médicament « {de} » a un effet indésirable documenté : le symptôme « {vers} ». | Le symptôme « {de} » est un effet indésirable documenté du médicament « {vers} ». |
| `CONTIENT` | Le médicament « {de} » contient la substance « {vers} ». | La substance « {de} » est contenue dans le médicament « {vers} ». |
| `INTERAGIT_AVEC` | Une interaction est documentée entre « {de} » et « {vers} ». | (identique, la relation n'a pas de sens) |

---

## 6. Variables du `.env` et comptes

P3 écrit le `.env.example` au J1 avec ces variables. Chacun remplit les siennes dans son propre `.env`.

| Variable | Qui s'en sert | Contenu |
|---|---|---|
| `MONGO_URI` | P1 (import, schémas) | Compte **d'import** MongoDB |
| `MONGO_URI_LECTURE` | P3 (API), P2 (synchronisation) | Compte **lecture seule** MongoDB |
| `MONGO_DB` | tous | `biograph` |
| `NEO4J_URI` | P2, P3 | `bolt://localhost:7687` |
| `NEO4J_USER`, `NEO4J_PASSWORD` | P2 (contraintes, synchronisation), Docker | Compte principal Neo4j |
| `NEO4J_USER_LECTURE`, `NEO4J_PASSWORD_LECTURE` | P3 (API) | Compte lecture seule Neo4j (voir la note) |

- **Avant le J3**, `MONGO_URI_LECTURE` a la même valeur que `MONGO_URI` (le compte lecture n'existe pas encore). P1 le crée au J3 (E9).
- **Note sur Neo4j :** à vérifier par P2 au J2. L'édition gratuite (Community) de Neo4j est susceptible de ne permettre qu'**un seul utilisateur**. Si c'est le cas, les variables `_LECTURE` contiennent les mêmes valeurs que `NEO4J_USER` et `NEO4J_PASSWORD`, et la lecture seule est garantie **par le code** : `acces_neo4j.py` n'exécute que des requêtes `MATCH` (via `execute_read`). P2 prévient l'équipe de sa conclusion.
- Les vrais `.env` ne quittent jamais le PC de chacun.

---

## 7. Quand quelque chose se passe mal

| Situation | Que faire |
|---|---|
| **Un envoi est en retard** | Le dire au point du matin. Celui qui attend continue avec un substitut au même format : P3 lit directement les fichiers JSON de l'échantillon derrière une fonction qui a **la même signature** que le vrai module, puis remplace plus tard sans toucher au reste. |
| **Ce qu'on reçoit n'est pas conforme** | Ne pas le corriger soi-même. Écrire : où (route, fichier, fiche), le champ, la valeur attendue, la valeur reçue. L'envoyeur corrige avant le point du lendemain. |
| **Un format doit changer** | Décision à trois le jour même, ligne dans le journal de `FORMATS.md`, puis chacun adapte son code. |
| **Docker ne démarre pas** | Prévenir tout de suite. Utiliser MongoDB et Neo4j Desktop en local en attendant. |
| **Conflit dans Git** | Il vient presque toujours d'un fichier qui n'est pas le sien. Vérifier la section 3 : on demande la modification au propriétaire. |

---

## 8. Checklist de réception (à cocher le jour indiqué)

| Jour | À vérifier | Fait |
|---|---|---|
| J1 | Chacun a cloné et travaille sur sa branche ; `docker compose up -d` démarre les deux bases ; `/docs` s'affiche | ☐ |
| J1 | L'échantillon est autonome ; le modèle du graphe est validé par P1 | ☐ |
| J2 | `importer_echantillon.py` relancé deux fois : mêmes comptages ; `rechercher` et `obtenir_fiche` fonctionnent | ☐ |
| J3 | Deux synchronisations : mêmes comptages ; zéro référence introuvable ou liste envoyée à P1 ; compte lecture créé | ☐ |
| J4 | `lister_interactions`, `voisins` et `graphe` fonctionnent ; `/api/stats` affiche les vrais chiffres | ☐ |
| J5 | `chemin` fonctionne ; `/api/sources` et la page Sources s'affichent | ☐ |
| J6 | Version complète : toutes les routes de `FORMATS.md` répondent | ☐ |
| J8 | Communautés dans le graphe ; route ML ; tests `pytest` verts ; sécurité vérifiée | ☐ |
| J9 | Retours corrigés ; README complet ; code gelé | ☐ |
