# Sources de données et licences

> Outil pédagogique, aucun diagnostic médical.

Projet BioGraph Explorer. Ce document décrit, pour chaque source, la licence, les obligations qui en découlent et l'usage qu'en fait le projet. Il appartient à P1 (`docs/sources_licences.md`).

**Vérification :** les licences ont été vérifiées en ligne le 2026-12-17. Ce qui n'a pas pu être confirmé est signalé « Non confirmé » et traité par une règle de prudence, de sorte que ce document reste valable sans modification. La version, la date d'accès et l'URL exacte de chaque jeu **ne sont pas recopiées ici** : elles sont enregistrées dans la collection `sources` (voir règle 1).

---

## 1. Règles qui s'appliquent à tout le projet

1. **Une seule source de vérité.** Pour chaque source utilisée, la version, la licence, l'URL et la date d'accès sont enregistrées dans la collection `sources` (fichier `data/echantillon/sources.json` pour l'échantillon). Ce document ne les recopie pas, sauf pour HPO (section 4.1), afin de ne jamais diverger de la base.
2. **Usage académique et non commercial.** Le projet est un travail universitaire. Plusieurs sources interdisent l'usage commercial (CC BY-NC). Aucune donnée du projet ne doit être utilisée commercialement.
3. **Règle de la licence la plus stricte.** Quand deux indications de licence divergent pour une même source, on applique la plus stricte.
4. **Partage à l'identique (SA).** Les sources en CC BY-NC-SA imposent que les données dérivées soient partagées sous la même licence. Les fichiers dérivés de ces sources ne sont donc jamais publiés sous une licence plus ouverte.
5. **Attribution obligatoire.** Chaque source utilisée est citée dans l'application (page ou pied de page « Sources et licences »). Les mentions exactes sont en section 7.
6. **Contenu non modifié.** On ne modifie ni le sens des libellés ni les relations d'une source réelle. Filtrer (par exemple ignorer les annotations `NOT`) n'est pas modifier. Une donnée corrigée à la main ou inventée est `origine: "synthetique"`.
7. **Données brutes hors dépôt.** `data/raw/` n'est jamais publié sur GitHub (exclu par `.gitignore`). Le dépôt ne contient que les fichiers produits par nos scripts et un petit échantillon.
8. **Données synthétiques.** Les fiches `origine: "synthetique"` citent `SRC-001`. Elles servent aux tests, n'ont aucune valeur médicale et ne sont jamais présentées comme des faits.
9. **Pas de diagnostic.** L'application ne pose aucun diagnostic et ne conseille aucun traitement. Elle affiche des relations issues de sources documentées.
10. **Absence n'est pas sécurité.** Une interaction ou un effet absent de nos données ne veut pas dire qu'il n'existe pas : DDInter et SIDER sont incomplets (SIDER date de 2015). L'application ne présente jamais une absence comme une garantie.

---

## 2. Identifiants de sources réservés

Ces identifiants sont fixés dès maintenant pour que P1, P2 et P3 écrivent les mêmes `source_ids`. Les exemples de `FORMATS.md` (section 10) sont illustratifs : c'est ce tableau qui fait foi.

| Identifiant | Source | Type (`type`) | Origine |
|---|---|---|---|
| `SRC-001` | Données synthétiques de l'équipe | `synthetique` | `synthetique` |
| `SRC-002` | Hetionet | `jeu_de_donnees` | `reel` |
| `SRC-003` | Human Phenotype Ontology (HPO) | `ontologie` | `reel` |
| `SRC-004` | SIDER | `base_de_donnees` | `reel` |
| `SRC-005` | DDInter | `base_de_donnees` | `reel` |
| `SRC-006` | MedGen (identifiants seulement) | `base_de_donnees` | `reel` |

- Les identifiants `SRC-007` et suivants sont réservés aux sources du cahier des charges (jusqu'à 50 sources) : publications, fichiers par version, etc. Chacun s'ajoute avec la procédure de la section 9.
- Chaque identifiant a sa ligne dans `data/ids.csv` (`code_externe,id_metier`, par exemple `source:HPO,SRC-003`), pour rester stable à chaque réimport.
- DrugBank n'a **pas** d'identifiant : il n'est pas téléchargé (section 4.5).

---

## 3. Tableau récapitulatif

| Source | Rôle dans le projet | Licence | Usage commercial | Règle d'usage |
|---|---|---|---|---|
| Équipe (synthétique) | Données de test | Production de l'équipe (`SRC-001`) | Sans objet | Toujours `synthetique` |
| HPO | Maladies, symptômes, liens maladie-symptôme | Libre, avec citation, mention d'affichage et sans modification (4.1) | Voir licence HPO | Autorisée (`SRC-003`) |
| Hetionet | Médicaments, indications, effets, liens | Dépôt en CC0, mais chaque nœud et arête porte la licence de sa source | Selon la source | Autorisée, licence conservée par élément |
| DDInter | Interactions médicamenteuses | CC BY-NC-SA 4.0 | Non | Autorisée, non commercial, partage à l'identique |
| SIDER | Effets indésirables | Indications divergentes : on applique CC BY-NC-SA 4.0 | Non | Autorisée, non commercial, partage à l'identique |
| DrugBank | Médicaments, substances | CC BY-NC 4.0 (la plupart des jeux) ou licence académique | Non | Pas de téléchargement direct (4.5) |
| MedGen (NCBI/NLM) | Identifiants et correspondances entre vocabulaires | Pas de licence unique : chaque source agrégée a ses conditions | Selon la source | Identifiants uniquement |

---

## 4. Fiches par source

### 4.1 HPO (Human Phenotype Ontology) : `SRC-003`

- **Contenu utilisé** : `phenotype.hpoa` (annotations maladie-phénotype) et `hp.json` (ontologie des phénotypes).
- **URL** : https://hpo.jax.org (site) ; page de licence : https://human-phenotype-ontology.github.io/license.html
- **Obtention** : releases GitHub, https://github.com/obophenotype/human-phenotype-ontology/releases
- **Version utilisée** : 2026-12-09 (lue dans l'en-tête `#version:` de `phenotype.hpoa`). **Date d'accès** : 2026-12-16.
- **Conditions de la licence HPO** (les trois s'appliquent) :
  1. citer le HPO Consortium ;
  2. pour un service ou un produit, **afficher la mention de remerciement** de la section 7 (avec la version) ;
  3. ne modifier ni le contenu des fichiers HPO ni les relations logiques qu'ils contiennent.
- **Références à citer** :
  - Gargano MA, et al. « The Human Phenotype Ontology in 2024: phenotypes around the world ». *Nucleic Acids Research*, 52(D1):D1333-D1346, 2024. DOI 10.1093/nar/gkad1005.
  - Köhler S, et al. « The Human Phenotype Ontology project: linking molecular biology and disease through phenotype data ». *Nucleic Acids Research*, 42(D1):D966-D974, 2014. DOI 10.1093/nar/gkt1026 (référence que la page de licence HPO demande de citer).
- **Utilisation** : maladies (OMIM, ORPHA), symptômes et liens maladie-symptôme, tous `origine: "reel"`, source `SRC-003`.
- **Précautions** :
  - On garde seulement les annotations d'aspect `P` (phénotype), sans qualificateur `NOT` et sans fréquence `0/…`. C'est un filtre, pas une modification.
  - HPO ne fournit ni description de maladie ni catégorie : ces champs viennent d'ailleurs ou sont provisoires et le disent (`origine` et description provisoire).
  - OMIM et ORPHA peuvent décrire la même maladie : la règle de dédoublonnage est documentée dans le script d'import.
  - **Non confirmé** : des annotations de `phenotype.hpoa` proviennent d'OMIM, et des sources tierces indiquent qu'OMIM demande un contact avant réutilisation dans un autre logiciel. Règle de prudence : usage pédagogique non commercial seulement, le code OMIM sert d'identifiant, aucun texte OMIM n'est copié, et ce point est signalé dans le rapport.

### 4.2 Hetionet : `SRC-002`

- **Contenu** : réseau biomédical intégré, version 1.0 : 47 031 nœuds de 11 types, 2 250 197 relations de 24 types.
- **URL** : https://github.com/hetio/hetionet
- **Licence** : le contenu original du dépôt est en CC0. Le réseau intègre des données de nombreuses ressources, chacune avec sa licence. Les nœuds et arêtes portent un attribut `license` lorsque la source en a une.
- **Table des licences des ressources** : dépôt `dhimmel/integrate`, fichier `licenses/README.md`. Elle est compilée à la main par ses auteurs et peut contenir des erreurs. Exemples : Disease Ontology (CC BY 3.0), DrugCentral (CC BY 4.0), SIDER 4 (CC BY-NC-SA 4.0), DrugBank 4.2 (licence propre à DrugBank).
- **Règle projet** : à l'import, l'attribut `license` de chaque nœud et arête est lu et conservé. Les éléments sans licence, ou dont la licence interdit l'usage, ne sont pas importés comme réels (ils deviennent `synthetique` ou sont écartés). Les sources de Hetionet sont citées individuellement.
- **Citation** : Himmelstein DS, Lizee A, Hessler C, et al. « Systematic integration of biomedical knowledge prioritizes drugs for repurposing ». *eLife*, 2017. DOI 10.7554/eLife.26726.
- **Limites** :
  - La page principale n'indique pas de date de publication de la version 1.0 (les données datent de 2017).
  - Certains liens, par exemple maladie-symptôme, proviennent de fouille de texte : ils sont signalés dans les limites du projet.

### 4.3 DDInter : `SRC-005`

- **Contenu** : interactions médicamenteuses. Version **2.0**, dernière mise à jour du site : 2024-05-14. Les fichiers de téléchargement sont des CSV par classe ATC (8 sur la page de téléchargement).
- **URL** : https://ddinter2.scbdd.com/ ; téléchargement : https://ddinter2.scbdd.com/download/ ; conditions : https://ddinter2.scbdd.com/terms/
- **Licence** : CC BY-NC-SA 4.0 (attribution, non commercial, partage à l'identique), avec un avertissement du site : les données peuvent être incomplètes ou inexactes.
- **Gravité** : le site classe les interactions en `Major`, `Moderate`, `Minor` et `Unknown`. Correspondance du projet (documentée aussi dans le script d'import) :

  | DDInter | `gravite` dans la base |
  |---|---|
  | Major | `majeure` |
  | Moderate | `moderee` |
  | Minor | `mineure` |
  | Unknown | champ **omis** (jamais inventé) |

- **Utilisation** : interactions entre médicaments (`medicament_a_id` < `medicament_b_id`), avec la gravité quand elle existe. Une paire A-B et B-A n'est enregistrée qu'une fois.
- **Citations** :
  - Tian Y, Yi J, Wang N, Wu C, Peng J, Liu S, Yang G, Cao D. « DDInter 2.0: an enhanced drug interaction resource with expanded data coverage, new interaction types, and improved user interface ». *Nucleic Acids Research*, 53(D1):D1356-D1362, 2025. DOI 10.1093/nar/gkae726.
  - Xiong G, et al. « DDInter: an online drug-drug interaction database towards improving clinical decision-making and patient safety ». *Nucleic Acids Research*, 50(D1):D1200-D1207, 2022. DOI 10.1093/nar/gkab880.
- **À noter à l'import** : la date d'accès (jour du téléchargement) et la version `2.0` vont dans la collection `sources`. Les fichiers CSV bruts restent dans `data/raw/` (jamais sur GitHub).
- **Non confirmé** : le texte exact des conditions n'a pas pu être lu directement ; la licence CC BY-NC-SA 4.0 est confirmée par plusieurs projets qui citent la page officielle. On relit la page `terms` le jour du téléchargement et on garde la plus stricte des deux versions si elles diffèrent.

### 4.4 SIDER : `SRC-004`

- **Contenu** : effets indésirables de médicaments, version 4.1 (21 octobre 2015). Le site indique que cette version est la dernière : les données sont anciennes et SIDER n'est plus mis à jour.
- **URL** : https://sideeffects.embl.de/ ; téléchargement : https://sideeffects.embl.de/download/
- **Licences indiquées** : CC BY-NC-SA 4.0 (site de SIDER et table des licences de Hetionet). D'autres pages (dépôts de données, catalogues) citent CC BY ou CC BY-SA. Les indications divergent : **on applique la plus stricte, CC BY-NC-SA 4.0**.
- **Citation** : Kuhn M, Letunic I, Jensen LJ, Bork P. « The SIDER database of drugs and side effects ». *Nucleic Acids Research*, 44(D1):D1075-D1079, 2016.
- **Limites** (à signaler dans l'application) : données de 2015, extraites de notices par fouille de texte, avec des erreurs connues.

### 4.5 DrugBank (non utilisé en téléchargement direct)

- **URL** : https://go.drugbank.com/downloads
- **Licences** : la plupart des jeux de données sont en CC BY-NC 4.0. Une licence académique gratuite existe pour les étudiants, enseignants et chercheurs dont le travail n'est pas destiné principalement à un tiers commercial. Certains jeux Open Data sont en CC0.
- **Disponibilité** : au 2026-12-16, tous les téléchargements académiques étaient suspendus (« temporarily paused »).
- **Décision** : le projet ne télécharge pas DrugBank et ne lui attribue pas d'identifiant `SRC`. Si des données DrugBank sont nécessaires, elles passent par Hetionet (DrugBank 4.2, licence propre à DrugBank, conservée dans l'attribut `license`).
- **Clé externe** : la clé `drugbank` reste autorisée dans `codes_externes`, mais une valeur n'y est inscrite que si elle vient d'une source qui l'autorise.

### 4.6 MedGen (NCBI, National Library of Medicine) : `SRC-006`

- **URL** : https://www.ncbi.nlm.nih.gov/medgen/ (fichiers sur ftp.ncbi.nlm.nih.gov/pub/medgen/)
- **Contenu** : concepts de maladies et de phénotypes avec des identifiants alignés sur UMLS (CUI). MedGen agrège HPO, MeSH, OMIM, Orphanet, NCI, SNOMED CT, GTR, ClinVar et Mondo.
- **Licence** : la FAQ de MedGen ne donne pas de licence unique. Chaque source agrégée a ses propres conditions (OMIM et SNOMED CT notamment). Le texte de la politique de données NCBI n'a pas pu être consulté directement.
- **Règle projet (prudence)** : on utilise MedGen uniquement pour les identifiants et les correspondances (clé `medgen` de `codes_externes`), jamais pour copier du texte descriptif ou des définitions.
- **Mention** : « Courtesy of the U.S. National Library of Medicine », plus la citation recommandée dans la FAQ MedGen.

---

## 5. Quelle source pour quel champ

| Donnée | Source réelle | Origine dans la base |
|---|---|---|
| Maladies, symptômes, liens maladie-symptôme | HPO (`SRC-003`) | `reel` |
| Médicaments, substances, indications | Hetionet (`SRC-002`) | `reel` si la licence de l'élément le permet, sinon `synthetique` |
| Interactions | DDInter (`SRC-005`) | `reel` |
| Effets indésirables | Hetionet (`SRC-002`), SIDER (`SRC-004`) | `reel` si licence compatible, sinon `synthetique` |
| Identifiants croisés (`medgen`) | MedGen (`SRC-006`) | `reel`, identifiants seulement |
| Descriptions de maladies | À choisir, avec licence vérifiée avant usage | Provisoire tant que la source n'est pas ajoutée à ce tableau |
| Données de test | Équipe (`SRC-001`) | `synthetique` |

Les descriptions de maladies sont nécessaires au ML : une description provisoire est repérable par le début de son texte (« Description provisoire … ») et ne doit jamais servir à entraîner le modèle.

---

## 6. Licence des données publiées par le projet

- Les fichiers de données du dépôt (échantillon, exports) portent la mention : « Données dérivées de sources tierces. Chaque élément reste soumis à la licence de sa source (voir `docs/sources_licences.md`). Usage non commercial uniquement. »
- Le jeu de données du projet ne peut jamais être **plus ouvert** que la source la plus stricte qu'il contient. Tant qu'il contient DDInter ou SIDER, il est non commercial et en partage à l'identique.
- Le code Python et web est séparé des données : sa licence est choisie par l'équipe et n'affecte pas celle des données.

---

## 7. Mentions à afficher dans l'application

À placer dans une page ou un pied de page « Sources et licences » :

- « This service/product is using the Human Phenotype Ontology (version [version]). Find out more at http://www.human-phenotype-ontology.org. » *(texte exigé par HPO, à garder en anglais, avec le logo HPO si possible)*
- « Phénotypes et maladies : Human Phenotype Ontology (HPO consortium), version [version], accédée le [date]. »
- « Réseau biomédical : Hetionet (Himmelstein et al., eLife, 2017). Chaque relation conserve la licence de sa source. »
- « Interactions médicamenteuses : DDInter 2.0 (Tian et al., Nucleic Acids Research, 2025), licence CC BY-NC-SA 4.0. L'absence d'une interaction ne prouve pas qu'elle n'existe pas. »
- « Effets indésirables : SIDER 4.1 (Kuhn et al., Nucleic Acids Research, 2016), données de 2015. »
- « Identifiants : MedGen. Courtesy of the U.S. National Library of Medicine. »
- « Certaines données sont synthétiques et servent aux tests : elles n'ont aucune valeur médicale. »
- « Outil pédagogique, aucun diagnostic médical. »

Seules les sources effectivement présentes dans la collection `sources` sont affichées. Les champs entre crochets sont lus dans cette collection et ne sont jamais saisis à la main.

---

## 8. Ce qu'on publie sur GitHub

| Élément | Publié ? | Pourquoi |
|---|---|---|
| `data/raw/` (HPO, DDInter, SIDER bruts) | Non | Fichiers lourds, redistribution à ne pas faire |
| `data/echantillon/` | Oui | Petit échantillon pour P2 et P3, avec la mention de la section 6 |
| `data/propre/` (jeux complets) | Oui seulement si toutes les licences le permettent, sinon non | Règle de la licence la plus stricte |
| Scripts de téléchargement et d'import | Oui | Permettent de refaire le jeu sans redistribuer les données |
| `.env` | Jamais | Secrets (seul `.env.example` est livré) |

Si la redistribution d'une source est interdite ou incertaine : on publie le script de téléchargement et un petit échantillon seulement.

---

## 9. Ajouter une nouvelle source

Avant d'importer une source, dans l'ordre :

1. Lire sa page de licence et noter la phrase exacte qui s'applique.
2. Vérifier que l'usage académique et non commercial est permis, et si le partage à l'identique s'applique.
3. Ajouter la source à la collection `sources` (titre, type, URL, version, licence, date d'accès) et lui attribuer le prochain identifiant `SRC-xxx` dans `data/ids.csv`.
4. Ajouter une fiche à la section 4 et une ligne aux sections 2, 3 et 5 de ce document.
5. Ajouter la mention de la section 7.
6. Si la licence n'est pas claire, ne pas importer la source comme réelle.

---

## 10. Phrase pour le rapport et la soutenance

« Toutes nos sources sont citées avec leur version, leur licence et leur date d'accès. Nous appliquons la licence la plus stricte, nous n'utilisons les données qu'à titre pédagogique et non commercial, et nous ne publions pas les données brutes. »
