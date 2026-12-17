# Sources de données et licences

Projet BioGraph Explorer. Ce document décrit, pour chaque source, la licence, les obligations qui en découlent et l'usage qu'en fait le projet.

Les licences ont été vérifiées en ligne le 2026-12-17. Les points que nous n'avons pas pu confirmer sont signalés « Non confirmé » et traités par une règle de prudence, de sorte que ce document reste valable sans modification.

## 1. Règles qui s'appliquent à tout le projet

1. **Version et date d'accès : une seule source de vérité.** Pour chaque source utilisée, la version, la licence, l'URL et la date d'accès sont enregistrées dans la collection `sources` (fichier `data/echantillon/sources.json` pour l'échantillon). Ce document ne les recopie pas, sauf pour HPO (section 3.1), afin de ne pas diverger de la base.
2. **Usage académique et non commercial.** Le projet est un travail universitaire. Plusieurs sources interdisent l'usage commercial (CC BY-NC). Aucune donnée du projet ne doit être utilisée commercialement.
3. **Règle de la licence la plus stricte.** Quand deux indications de licence divergent pour une même source, on applique la plus stricte.
4. **Partage à l'identique (SA).** Les sources en CC BY-NC-SA imposent que des données dérivées soient partagées sous la même licence. Les fichiers dérivés de ces sources ne doivent donc pas être publiés sous une licence plus ouverte.
5. **Attribution obligatoire.** Chaque source utilisée est citée dans l'application (page ou pied de page « Sources ») avec son nom, sa version et sa date. Les mentions exactes sont en section 5.
6. **Contenu non modifié.** On ne modifie ni le sens des libellés ni les relations d'une source réelle. Une donnée modifiée ou inventée est `origine: "synthetique"`.
7. **Données brutes hors dépôt.** `data/raw/` n'est jamais publié sur GitHub (exclu par `.gitignore`). Le dépôt ne contient que les fichiers produits par nos scripts.
8. **Données synthétiques.** Les fiches `origine: "synthetique"` citent `SRC-001`. Elles servent aux tests, n'ont aucune valeur médicale et ne sont jamais présentées comme des faits.
9. **Pas de diagnostic.** L'application ne pose aucun diagnostic et ne conseille aucun traitement. Elle affiche des relations issues de sources documentées.

## 2. Tableau récapitulatif

| Source | Rôle dans le projet | Licence | Usage commercial | Règle d'usage |
|---|---|---|---|---|
| Équipe (données synthétiques) | Données de test | Production de l'équipe (`SRC-001`) | Sans objet | Toujours `synthetique` |
| HPO | Maladies, symptômes, liens maladie-symptôme | Libre, avec attribution et sans modification (voir 3.1) | Voir licence HPO | Autorisée (`SRC-003`) |
| Hetionet | Médicaments, indications, effets, liens | Dépôt en CC0, mais chaque nœud et arête porte la licence de sa source | Selon la source | Autorisée, licence conservée par élément |
| DDInter | Interactions médicamenteuses | CC BY-NC-SA 4.0 | Non | Autorisée, non commercial, partage à l'identique |
| SIDER | Effets indésirables | CC BY 4.0 (Zenodo) ou CC BY-NC-SA 4.0 (table Hetionet) : on applique CC BY-NC-SA 4.0 | Non | Autorisée, non commercial, partage à l'identique |
| DrugBank | Médicaments, substances | CC BY-NC 4.0 (la plupart des jeux) ou licence académique | Non | Pas de téléchargement direct (voir 3.5) |
| MedGen (NCBI/NLM) | Identifiants et correspondances entre vocabulaires | Pas de licence unique, chaque source agrégée a ses conditions | Selon la source | Identifiants uniquement |

## 3. Fiches par source

### 3.1 HPO (Human Phenotype Ontology)

- **Contenu utilisé** : `phenotype.hpoa` (annotations maladie-phénotype) et `hp.json` (ontologie des phénotypes).
- **URL** : https://hpo.jax.org
- **Obtention** : releases GitHub, https://github.com/obophenotype/human-phenotype-ontology/releases
- **Version utilisée** : 2026-12-09 (lue dans l'en-tête `#version:` de `phenotype.hpoa`).
- **Date d'accès** : 2026-12-16.
- **Licence** : https://hpo.jax.org/app/license. Utilisation libre, avec citation du HPO consortium, affichage de la version et de la date, et sans modification du contenu ni des relations.
- **Utilisation** : maladies (OMIM, ORPHA), symptômes et liens maladie-symptôme, tous `origine: "reel"`, source `SRC-003`.
- **Précautions** :
  - On garde seulement les annotations d'aspect `P` (phénotype), sans qualificateur `NOT` et sans fréquence `0/…`.
  - HPO ne fournit ni description de maladie ni catégorie : ces champs viennent d'ailleurs ou sont provisoires et le disent.
  - OMIM et ORPHA peuvent décrire la même maladie : la règle de dédoublonnage est documentée dans le script d'import.

### 3.2 Hetionet

- **Contenu** : réseau biomédical intégré, version 1.0 : 47 031 nœuds de 11 types, 2 250 197 relations de 24 types.
- **URL** : https://github.com/hetio/hetionet
- **Licence** : le contenu original du dépôt est en CC0. Le réseau intègre des données de nombreuses ressources, chacune avec sa licence. Les nœuds et arêtes portent un attribut `license` lorsque la source en a une.
- **Table des licences des ressources** : dépôt `dhimmel/integrate`, fichier `licenses/README.md`. Elle est compilée à la main par ses auteurs et peut contenir des erreurs. Exemples : Disease Ontology (CC BY 3.0), DrugCentral (CC BY 4.0), SIDER 4 (CC BY-NC-SA 4.0), DrugBank 4.2 (licence propre à DrugBank).
- **Règle projet** : à l'import, l'attribut `license` de chaque nœud et arête est lu et conservé. Les éléments sans licence, ou dont la licence interdit l'usage, ne sont pas importés comme réels. Les sources de Hetionet sont citées individuellement.
- **Citation** : Himmelstein DS, Lizee A, Hessler C, et al. « Systematic integration of biomedical knowledge prioritizes drugs for repurposing ». *eLife*, 2017. DOI 10.7554/eLife.26726.
- **Limites** :
  - La page principale n'indique pas de date de publication de la version 1.0.
  - Certains liens, par exemple maladie-symptôme, proviennent de fouille de texte : ils sont signalés dans les limites du projet.

### 3.3 DDInter

- **Contenu** : interactions médicamenteuses, en 8 fichiers CSV.
- **URL** : https://ddinter.scbdd.com/download/
- **Licence** : CC BY-NC-SA 4.0 (non commercial, partage à l'identique, attribution).
- **Utilisation** : interactions entre médicaments (`medicament_a_id` < `medicament_b_id`), avec la gravité si le fichier l'indique.
- **Non confirmé** : présence et libellés exacts du champ de gravité. À vérifier à l'import, et la correspondance vers `mineure | moderee | majeure` est documentée dans le script.

### 3.4 SIDER

- **Contenu** : effets indésirables de médicaments, version 4.1 (21 octobre 2015, MedDRA 16.1). Le site indique que les données datent de 2015 et que SIDER n'est plus financé.
- **URL** : https://sideeffects.embl.de/
- **Licences indiquées** : CC BY 4.0 sur l'enregistrement Zenodo (DOI 10.5281/zenodo.7877720), et CC BY-NC-SA 4.0 dans la table des licences de Hetionet. Les deux indications divergent : on applique la plus stricte, CC BY-NC-SA 4.0.
- **Citation** : Kuhn M, Letunic I, Jensen LJ, Bork P. « The SIDER database of drugs and side effects ». *Nucleic Acids Research*, 44(D1):D1075-D1079, 2016.
- **Limite** : données anciennes, à signaler dans l'application.

### 3.5 DrugBank

- **URL** : https://go.drugbank.com/downloads
- **Licences** : la plupart des jeux de données sont en CC BY-NC 4.0. Une licence académique gratuite existe pour les étudiants, enseignants et chercheurs dont le travail n'est pas destiné principalement à un tiers commercial. Certains jeux Open Data sont en CC0.
- **Disponibilité** : au 2026-12-16, tous les téléchargements académiques étaient suspendus (« temporarily paused »).
- **Décision** : le projet ne télécharge pas DrugBank. Si des données DrugBank sont nécessaires, elles passent par Hetionet (DrugBank 4.2, licence propre à DrugBank, conservée dans l'attribut `license`).
- **Clé externe** : la clé `drugbank` reste autorisée dans `codes_externes`, mais une valeur n'y est inscrite que si elle vient d'une source qui l'autorise.

### 3.6 MedGen (NCBI, National Library of Medicine)

- **URL** : https://www.ncbi.nlm.nih.gov/medgen/ (fichiers sur ftp.ncbi.nlm.nih.gov/pub/medgen/)
- **Contenu** : concepts de maladies et de phénotypes avec des identifiants alignés sur UMLS (CUI). MedGen agrège HPO, MeSH, OMIM, Orphanet, NCI, SNOMED CT, GTR, ClinVar et Mondo.
- **Licence** : la FAQ de MedGen ne donne pas de licence. Chaque source agrégée a ses propres conditions (OMIM et SNOMED CT notamment). Le texte de la politique de données NCBI n'a pas pu être consulté directement.
- **Règle projet (prudence)** : on utilise MedGen uniquement pour les identifiants et les correspondances (clé `medgen` de `codes_externes`), jamais pour copier du texte descriptif ou des définitions.
- **Mention** : « Courtesy of the U.S. National Library of Medicine », plus la citation recommandée dans la FAQ MedGen.

## 4. Quelle source pour quel champ

| Donnée | Source réelle | Origine dans la base |
|---|---|---|
| Maladies, symptômes, liens maladie-symptôme | HPO | `reel` |
| Médicaments, substances, indications | Hetionet | `reel` si la licence de l'élément le permet, sinon `synthetique` |
| Interactions | DDInter | `reel` |
| Effets indésirables | Hetionet, SIDER | `reel` si licence compatible, sinon `synthetique` |
| Descriptions de maladies | À choisir, avec licence vérifiée avant usage | Provisoire tant que la source n'est pas ajoutée à ce tableau |
| Données de test | Équipe (`SRC-001`) | `synthetique` |

## 5. Mentions à afficher dans l'application

À placer dans une page ou un pied de page « Sources et licences » :

- « Phénotypes et maladies : Human Phenotype Ontology (HPO consortium), version [version], accédée le [date]. »
- « Réseau biomédical : Hetionet (Himmelstein et al., eLife, 2017). Chaque relation conserve la licence de sa source. »
- « Interactions médicamenteuses : DDInter, licence CC BY-NC-SA 4.0. »
- « Effets indésirables : SIDER 4.1 (Kuhn et al., Nucleic Acids Research, 2016). »
- « Identifiants : MedGen. Courtesy of the U.S. National Library of Medicine. »
- « Certaines données sont synthétiques et servent aux tests : elles n'ont aucune valeur médicale. »

Seules les sources effectivement présentes dans la collection `sources` sont affichées. Les champs entre crochets sont lus dans cette collection et ne sont jamais saisis à la main.

## 6. Ajouter une nouvelle source

Avant d'importer une source, dans l'ordre :

1. Lire sa page de licence et noter la phrase exacte qui s'applique.
2. Vérifier que l'usage académique et non commercial est permis, et si le partage à l'identique s'applique.
3. Ajouter la source à la collection `sources` (nom, type, URL, version, licence, date d'accès) et lui attribuer un identifiant `SRC-xxx` dans `data/ids.csv`.
4. Ajouter une fiche à la section 3 et une ligne aux sections 2 et 4 de ce document.
5. Ajouter la mention de la section 5.
6. Si la licence n'est pas claire, ne pas importer la source comme réelle.
