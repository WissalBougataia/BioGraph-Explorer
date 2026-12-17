# FORMATS.md — BioGraph Explorer

> Outil pédagogique, aucun diagnostic médical.

Ce fichier est **la référence unique** des trois membres. P1 (données, MongoDB, ML), P2 (Neo4j, algorithmes) et P3 (application) l'utilisent pour que leurs parties s'emboîtent sans surprise. Il se place dans `docs/FORMATS.md`.

**Règle de base :** ces formats sont **figés à la fin de la réunion du jour 1**. Un changement n'est permis que s'il bloque réellement quelqu'un. Dans ce cas :

1. on en parle à trois, le jour même ;
2. on l'écrit dans le **journal des changements** (section 11), avec la date ;
3. celui qui change met à jour son code **et** prévient les deux autres.

---

## 1. Règles générales

| Sujet | Règle |
|---|---|
| Encodage | UTF-8 partout (fichiers, API, bases) |
| Noms de champs | `snake_case`, minuscules, **sans accents** (`symptomes_associes`, jamais `symptômes_associés`) |
| Noms de collections | minuscules, sans accents, au pluriel |
| Dates | Format ISO : `AAAA-MM-JJ` (ex. `2026-12-18`) |
| Langue des données | Les noms et descriptions **gardent la langue de la source** (on ne traduit pas, pour ne pas introduire d'erreurs). Les libellés de l'interface sont en français. |
| Texte | Espaces en trop supprimés (début, fin, doubles espaces). La casse d'origine est conservée. |
| Valeur absente | Un champ optionnel sans valeur est **omis** (pas de `""`, pas de `"N/A"`). Les listes vides sont `[]`. |
| Avertissement | Texte unique : `Outil pédagogique, aucun diagnostic médical.` |

---

## 2. Identifiants (`id_metier`)

| Type | Préfixe | Exemple | Collection |
|---|---|---|---|
| Maladie | `MAL` | `MAL-001` | `maladies` |
| Symptôme | `SYM` | `SYM-001` | `symptomes` |
| Médicament | `MED` | `MED-001` | `medicaments` |
| Substance active | `SUB` | `SUB-001` | `substances_actives` |
| Interaction | `INT` | `INT-001` | `interactions` |
| Source | `SRC` | `SRC-001` | `sources` |

- **Format exact :** `^(MAL|SYM|MED|SUB|INT|SRC)-[0-9]{3}$` (préfixe, tiret, 3 chiffres). Cette expression sert à la validation partout (schémas, API).
- Un identifiant est **unique et ne change jamais**.
- **Stabilité :** P1 garde un fichier `data/ids.csv` (colonnes `code_externe,id_metier`). Quand on réimporte, un même élément reçoit le **même** identifiant. Sans cela, les liens de P2 casseraient à chaque import.
- **Source réservée :** `SRC-001` = « Données synthétiques de l'équipe ». Tout document `synthetique` cite `SRC-001` dans ses `source_ids`.

---

## 3. Valeurs fixes (listes fermées)

| Champ | Valeurs autorisées |
|---|---|
| `origine` | `reel`, `synthetique` |
| `categories` (maladies) | `neurologique`, `cardiovasculaire`, `respiratoire`, `digestive`, `infectieuse`, `endocrinienne_metabolique`, `autre` |
| `gravite` (interactions) | `mineure`, `moderee`, `majeure` ; **omise** si la source ne la donne pas |
| `type` (sources) | `base_de_donnees`, `ontologie`, `jeu_de_donnees`, `synthetique` |
| `type` (entités, dans l'API) | `maladie`, `symptome`, `medicament`, `substance` |
| `codes_externes` (clés) | `medgen`, `hpo`, `drugbank`, `sider`, `hetionet` (valeurs en texte) |

**Seule exception modifiable :** la liste `categories`. Le ML a besoin de 4 à 6 catégories avec au moins 30 fiches chacune. Au jour 6, P1 peut retirer une catégorie trop pauvre, et **prévient** les deux autres.

---

## 4. Collections MongoDB

Champs communs à **tous** les documents : `id_metier`, `origine`, `date_import`. Tous sauf `sources` ont aussi `source_ids` (au moins une source, qui doit exister).

### 4.1 `maladies`

| Champ | Type | Obligatoire |
|---|---|---|
| `id_metier` | texte (`MAL-NNN`) | oui |
| `nom` | texte | oui |
| `synonymes` | liste de textes | non |
| `description` | texte | oui (le ML s'en sert) |
| `categories` | liste de valeurs fixes | non |
| `codes_externes` | objet | non |
| `symptomes_associes` | liste de **liens** (voir ci-dessous) | non |
| `origine`, `source_ids`, `date_import` | communs | oui |

**Un lien imbriqué** (dans `symptomes_associes`, `indications`, `effets_indesirables`) a toujours cette forme :

```json
{ "symptome_id": "SYM-014", "source_ids": ["SRC-003"], "origine": "reel" }
```

Le champ qui désigne la cible change : `symptome_id` ou `maladie_id`. Un lien a **toujours** ses propres `source_ids` (au moins une) et son `origine`.

### 4.2 `symptomes`

`id_metier`, `nom`, `definition` (texte, optionnel), `synonymes`, `codes_externes`, + champs communs.

### 4.3 `medicaments`

| Champ | Type | Obligatoire |
|---|---|---|
| `id_metier`, `nom` | texte | oui |
| `synonymes` | liste de textes | non |
| `informations` | objet libre (forme, classe, etc., **c'est la partie variable**) | non |
| `indications` | liste de liens `{maladie_id, source_ids, origine}` | non |
| `effets_indesirables` | liste de liens `{symptome_id, source_ids, origine}` | non |
| `substances_ids` | liste d'identifiants `SUB-NNN` | non |
| `codes_externes` | objet | non |
| communs | `origine`, `source_ids`, `date_import` | oui |

### 4.4 `substances_actives`

`id_metier`, `nom`, `synonymes`, `codes_externes`, + champs communs.

### 4.5 `interactions`

| Champ | Type | Obligatoire |
|---|---|---|
| `id_metier` | `INT-NNN` | oui |
| `medicament_a_id`, `medicament_b_id` | `MED-NNN` | oui |
| `description` | texte | oui |
| `contexte` | texte | non |
| `gravite` | valeur fixe | non |
| communs | `origine`, `source_ids`, `date_import` | oui |

**Règle de la paire :** `medicament_a_id` est toujours **inférieur** à `medicament_b_id` (ordre alphabétique, donc `MED-003` / `MED-012`, jamais l'inverse). Ainsi l'index unique sur la paire refuse automatiquement le doublon « A–B » et « B–A », et `medicament_a_id` ≠ `medicament_b_id`.

### 4.6 `sources`

| Champ | Type | Obligatoire |
|---|---|---|
| `id_metier` | `SRC-NNN` | oui |
| `titre` | texte | oui |
| `type` | valeur fixe | oui |
| `url` | texte | non |
| `version` | texte | non |
| `licence` | texte | oui |
| `date_acces` | date ISO | oui |
| `origine`, `date_import` | communs | oui |

(Les sources n'ont pas de `source_ids`.)

### 4.7 Index MongoDB (rappel du cahier des charges)

- Unique sur `id_metier`, dans chaque collection.
- `interactions` : unique sur (`medicament_a_id`, `medicament_b_id`).
- Index texte sur `nom` et `synonymes` pour `maladies`, `symptomes`, `medicaments` et `substances_actives`.

---

## 5. Graphe Neo4j

### 5.1 Nœuds

Neo4j garde **le minimum** : de quoi relier et afficher. Les fiches complètes restent dans MongoDB.

| Label | Collection source | Propriétés |
|---|---|---|
| `Maladie` | `maladies` | `id_metier`, `nom`, `categories`, `origine` |
| `Symptome` | `symptomes` | `id_metier`, `nom`, `origine` |
| `Medicament` | `medicaments` | `id_metier`, `nom`, `origine` |
| `SubstanceActive` | `substances_actives` | `id_metier`, `nom`, `origine` |
| `Source` | `sources` | `id_metier`, `titre`, `type`, `licence` |

Propriétés calculées par P2 (optionnelles) : `pagerank` (sur `Medicament`) et `communaute` (entier, sur `Maladie` et `Symptome`).

### 5.2 Relations

| Relation | Direction | Créée à partir de (MongoDB) | Propriétés |
|---|---|---|---|
| `ASSOCIEE_A` | Maladie → Symptome | `maladies.symptomes_associes` | `source_ids`, `origine` (ceux du lien) |
| `INDIQUE_POUR` | Medicament → Maladie | `medicaments.indications` | `source_ids`, `origine` (ceux du lien) |
| `PROVOQUE_EFFET` | Medicament → Symptome | `medicaments.effets_indesirables` | `source_ids`, `origine` (ceux du lien) |
| `CONTIENT` | Medicament → SubstanceActive | `medicaments.substances_ids` | `source_ids`, `origine` (**du médicament**) |
| `INTERAGIT_AVEC` | Medicament — Medicament (**sans flèche**) | `interactions` | `source_ids`, `origine`, `interaction_id`, `gravite` (si elle existe) |
| `SOUTENU_PAR` | entité → Source | `source_ids` de chaque fiche | aucune |

### 5.3 Règles du graphe

1. Les nœuds sont créés **avant** les relations, avec `MERGE` sur `id_metier`.
2. Une référence vers un identifiant introuvable est **signalée** dans les journaux et **ne crée aucun lien**.
3. Une interaction = **une seule** relation par paire, lue dans les deux sens.
4. **Les chemins excluent `SOUTENU_PAR`**, et l'API du graphe ne renvoie jamais de nœud `Source` (les sources s'affichent dans les fiches).
5. Relancer la synchronisation donne **exactement les mêmes comptages**.

### 5.4 Libellés français des relations

Ce texte est utilisé dans les phrases du « chemin raconté » et dans l'interface. Il ne dit **jamais** « cause » ni « traitement recommandé ».

| Relation | `libelle` |
|---|---|
| `ASSOCIEE_A` | association documentée |
| `INDIQUE_POUR` | indication documentée |
| `PROVOQUE_EFFET` | effet indésirable documenté |
| `CONTIENT` | contient |
| `INTERAGIT_AVEC` | interaction documentée |
| `SOUTENU_PAR` | source |

---

## 6. API (FastAPI)

### 6.1 Conventions

- JSON en UTF-8, clés en `snake_case`.
- Routes en lecture seule (`GET`).
- Une **liste** a toujours la forme `{ "total": n, "tri": "...", "resultats": [ ... ] }`. Le champ `tri` vaut `alphabetique` ou `nombre_de_sources` (le cahier exige que le tri soit indiqué). Pas de score, pas de probabilité de maladie.
- Chaque lien et chaque fiche indiquent `origine` et `source_ids`.

**Paramètres et limites :**

| Paramètre | Règle |
|---|---|
| `q` | 2 à 100 caractères |
| `type` (recherche) | `tous` (défaut), `maladie`, `symptome`, `medicament`, `substance` |
| `{type}` (chemin d'URL) | `maladie`, `symptome`, `medicament`, `substance` |
| `{id}` | doit respecter le format de la section 2 |
| `limite` | 1 à 50 (défaut 20) |
| `profondeur` | 1 à 3 (défaut 2) |
| Taille du graphe | 300 nœuds au maximum (`tronque: true` si dépassé) |
| Longueur d'un chemin | 4 relations au maximum |

**Format des erreurs** (toujours le même) :

```json
{ "erreur": { "code": "introuvable", "message": "Aucune fiche pour l'identifiant MAL-999." } }
```

| Situation | Statut HTTP | `code` |
|---|---|---|
| Entrée invalide | 400 | `entree_invalide` |
| Identifiant inconnu | 404 | `introuvable` |
| Trop de demandes | 429 | `trop_de_requetes` |
| Panne interne (sans détail technique) | 500 | `erreur_interne` |

### 6.2 Les neuf routes

**`GET /api/stats`**

```json
{
  "maladies": 250, "symptomes": 250, "medicaments": 250,
  "substances": 100, "interactions": 300, "sources": 50,
  "origine": { "reel": 900, "synthetique": 300 },
  "avertissement": "Outil pédagogique, aucun diagnostic médical."
}
```

**`GET /api/recherche?q=&type=`**

```json
{
  "requete": "migraine", "type": "tous",
  "total": 1, "tri": "alphabetique",
  "resultats": [
    { "id_metier": "MAL-001", "type": "maladie", "nom": "Migraine",
      "origine": "reel", "nb_sources": 2 }
  ]
}
```

**`GET /api/entites/{type}/{id}`** — la fiche et ses sources

```json
{
  "type": "maladie",
  "fiche": { "id_metier": "MAL-001", "nom": "Migraine", "description": "..." },
  "sources": [
    { "id_metier": "SRC-003", "titre": "Human Phenotype Ontology",
      "licence": "...", "url": "...", "version": "..." }
  ]
}
```

`fiche` = le document MongoDB tel quel, **sans** `_id`.

**`GET /api/entites/{type}/{id}/relations`** — les voisins directs

```json
{
  "id_metier": "MAL-001", "total": 2, "tri": "alphabetique",
  "resultats": [
    { "id_metier": "SYM-014", "type": "symptome", "nom": "Nausea",
      "relation": "ASSOCIEE_A", "libelle": "association documentée",
      "sens": "sortant", "source_ids": ["SRC-003"], "origine": "reel" }
  ]
}
```

`sens` vaut `sortant`, `entrant` ou `non_oriente` (interactions).

**`GET /api/graphe/{type}/{id}?profondeur=2`**

```json
{
  "centre": "MAL-001", "profondeur": 2, "tronque": false, "limite": 300,
  "noeuds": [
    { "id": "MAL-001", "type": "maladie", "nom": "Migraine",
      "origine": "reel", "communaute": 3 }
  ],
  "liens": [
    { "id": "MAL-001|ASSOCIEE_A|SYM-014", "de": "MAL-001", "vers": "SYM-014",
      "type": "ASSOCIEE_A", "libelle": "association documentée",
      "source_ids": ["SRC-003"], "origine": "reel" }
  ]
}
```

`communaute` est omis si Louvain n'a pas encore tourné. L'`id` d'un lien est `de|TYPE|vers` ; pour une interaction, `de` est le plus petit identifiant des deux.

**`GET /api/chemins?de=&vers=`**

```json
{
  "de": "MED-003", "vers": "MAL-010", "trouve": true, "longueur": 2,
  "noeuds": [ { "id": "MED-003", "type": "medicament", "nom": "...", "origine": "reel" } ],
  "liens": [ { "id": "...", "de": "...", "vers": "...", "type": "...", "libelle": "...",
               "source_ids": ["SRC-002"], "origine": "reel" } ],
  "etapes": [
    { "de": "MED-003", "vers": "SYM-014", "type": "PROVOQUE_EFFET",
      "phrase": "Le médicament X a un effet indésirable documenté : le symptôme Y.",
      "source_ids": ["SRC-002"], "origine": "reel" }
  ]
}
```

`noeuds` et `liens` ont **le même format que dans `/api/graphe`**, pour que le même code d'affichage serve aux deux. Si aucun chemin n'existe : `"trouve": false`, `"etapes": []`, `"noeuds": []`, `"liens": []`. Ce n'est **pas** une erreur. Une `phrase` utilise toujours le `libelle` de la section 5.4.

**`GET /api/interactions`**

```json
{
  "total": 300, "tri": "alphabetique",
  "resultats": [
    { "id_metier": "INT-001",
      "medicament_a": { "id_metier": "MED-003", "nom": "..." },
      "medicament_b": { "id_metier": "MED-012", "nom": "..." },
      "description": "...", "contexte": "...", "gravite": "moderee",
      "source_ids": ["SRC-002"], "origine": "reel" }
  ]
}
```

**`GET /api/sources`**

```json
{
  "total": 50, "tri": "alphabetique",
  "resultats": [
    { "id_metier": "SRC-002", "titre": "...", "type": "base_de_donnees",
      "url": "...", "version": "...", "licence": "...",
      "date_acces": "2026-12-18", "origine": "reel" }
  ]
}
```

**`GET /api/ml/categorie/{id}`** (bonus)

```json
{
  "id_metier": "MAL-001",
  "categorie_predite": "neurologique",
  "categorie_source": "neurologique",
  "mots_importants": [ { "mot": "headache", "poids": 1.8 } ],
  "experimental": true,
  "avertissement": "Outil pédagogique, aucun diagnostic médical."
}
```

---

## 7. Vocabulaire

| On écrit | On n'écrit **jamais** |
|---|---|
| association documentée | cause, provoque (pour une maladie) |
| indication documentée | traitement recommandé, soigne, guérit |
| effet indésirable documenté | risque de, probabilité de |
| interaction documentée | à éviter, dangereux (sauf si la source le dit mot pour mot) |

Aucun score ni probabilité de maladie. Aucun formulaire de saisie de symptômes pour deviner une maladie.

---

## 8. Fichiers et dossiers

```
biograph-explorer/
├── backend/            P3 : FastAPI
├── frontend/           P3 : pages web
├── data/
│   ├── raw/            données brutes (jamais sur GitHub)
│   ├── propre/         données nettoyées (P1)
│   ├── echantillon/    petit échantillon pour P2 et P3
│   └── ids.csv         correspondance code_externe → id_metier
├── scripts/
│   ├── mongo/          P1 : import, schémas, requêtes
│   └── graphe/         P2 : contraintes, synchronisation, requêtes Cypher
└── docs/               FORMATS.md, modèles
```

**Échantillon (livré par P1 le soir du jour 1)** — dans `data/echantillon/` :

- un fichier par collection : `maladies.json`, `symptomes.json`, `medicaments.json`, `substances_actives.json`, `interactions.json`, `sources.json` ;
- chaque fichier est une **liste JSON** de documents, au format de la section 4 ;
- environ 20 fiches par type ;
- **autonome :** chaque identifiant cité (`symptome_id`, `substances_ids`, `source_ids`, `medicament_a_id`…) **existe** dans l'échantillon, car P2 et P3 ne doivent pas rencontrer de référence cassée ;
- il contient au moins **une chaîne complète** (maladie → symptôme ← médicament → substance, plus une interaction) pour tester le chemin raconté.

---

## 9. Travail d'équipe

| Sujet | Règle |
|---|---|
| Branches | `p1-donnees`, `p2-graphe`, `p3-application`. On fusionne vers `main` seulement quand le travail fonctionne, et on prévient les deux autres. |
| Messages de commit | En français, commencent par un verbe : `Ajoute le schéma des maladies` |
| Secrets | Jamais dans le code ni sur GitHub. Chacun a son `.env`, le modèle est `.env.example`. |
| Point quotidien | 15 minutes chaque matin. Trois questions : ce qui est fini, ce qui bloque, ce qui sera livré ce soir. Heure : `____` Canal de discussion : `____` |
| Propriété des formats | Section 4 : P1. Section 5 : P2. Section 6 : P3. Un changement dans sa section se fait avec l'accord des deux autres. |

---

## 10. Exemples complets

**Maladie (MongoDB)**

```json
{
  "id_metier": "MAL-001",
  "nom": "Migraine",
  "synonymes": ["Migraine headache"],
  "description": "Recurrent headache disorder ...",
  "categories": ["neurologique"],
  "codes_externes": { "medgen": "C0149931" },
  "symptomes_associes": [
    { "symptome_id": "SYM-014", "source_ids": ["SRC-003"], "origine": "reel" }
  ],
  "origine": "reel",
  "source_ids": ["SRC-001", "SRC-003"],
  "date_import": "2026-12-18"
}
```

**Médicament (MongoDB)**

```json
{
  "id_metier": "MED-003",
  "nom": "Paracetamol",
  "informations": { "forme": "comprimé" },
  "indications": [
    { "maladie_id": "MAL-001", "source_ids": ["SRC-002"], "origine": "reel" }
  ],
  "effets_indesirables": [
    { "symptome_id": "SYM-020", "source_ids": ["SRC-004"], "origine": "reel" }
  ],
  "substances_ids": ["SUB-007"],
  "origine": "reel",
  "source_ids": ["SRC-002"],
  "date_import": "2026-12-18"
}
```

**Interaction (MongoDB)**

```json
{
  "id_metier": "INT-001",
  "medicament_a_id": "MED-003",
  "medicament_b_id": "MED-012",
  "description": "Interaction documentée entre ...",
  "gravite": "moderee",
  "origine": "reel",
  "source_ids": ["SRC-002"],
  "date_import": "2026-12-18"
}
```

**Source (MongoDB)**

```json
{
  "id_metier": "SRC-001",
  "titre": "Données synthétiques de l'équipe",
  "type": "synthetique",
  "licence": "Usage pédagogique interne",
  "date_acces": "2026-12-18",
  "origine": "synthetique",
  "date_import": "2026-12-18"
}
```

---

## 11. Journal des changements

| Date | Section | Changement | Décidé par | Prévenus |
|---|---|---|---|---|
| | | | | |
