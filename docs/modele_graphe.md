# Modèle du graphe
Outil pédagogique, aucun diagnostic médical.

## Nœuds
| Nœud | Collection MongoDB | Propriétés |
|---|---|---|
| Maladie | maladies | id_metier, nom, categories, origine |
| Symptome | symptomes | id_metier, nom, origine |
| Medicament | medicaments | id_metier, nom, origine |
| SubstanceActive | substances_actives | id_metier, nom, origine |
| Source | sources | id_metier, titre, type, licence |

Propriétés calculées plus tard (optionnelles) : pagerank (Medicament), communaute (Maladie, Symptome).

## Relations
| Relation | De → vers | Vient de | Propriétés |
|---|---|---|---|
| ASSOCIEE_A | Maladie → Symptome | maladies.symptomes_associes | source_ids, origine (du lien) |
| INDIQUE_POUR | Medicament → Maladie | medicaments.indications | source_ids, origine (du lien) |
| PROVOQUE_EFFET | Medicament → Symptome | medicaments.effets_indesirables | source_ids, origine (du lien) |
| CONTIENT | Medicament → SubstanceActive | medicaments.substances_ids | source_ids, origine (du médicament) |
| INTERAGIT_AVEC | Medicament — Medicament | interactions (medicament_a_id, medicament_b_id) | source_ids, origine, interaction_id, gravite (si elle existe) |
| SOUTENU_PAR | entité → Source | source_ids des fiches | aucune |

## Règles
1. Les nœuds sont créés avant les relations, avec MERGE sur id_metier.
2. Une référence introuvable est signalée dans les journaux et ne crée aucun lien.
3. Une interaction = une seule relation par paire, lue dans les deux sens.
4. Les chemins excluent SOUTENU_PAR, et l'API du graphe ne renvoie jamais de nœud Source.
5. Relancer la synchronisation donne exactement les mêmes comptages.
6. Aucun lien n'est inventé. Un lien synthétique a origine = "synthetique".