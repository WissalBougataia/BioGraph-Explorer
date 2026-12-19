CREATE CONSTRAINT maladie_id_unique IF NOT EXISTS FOR (n:Maladie) REQUIRE n.id_metier IS UNIQUE;
CREATE CONSTRAINT symptome_id_unique IF NOT EXISTS FOR (n:Symptome) REQUIRE n.id_metier IS UNIQUE;
CREATE CONSTRAINT medicament_id_unique IF NOT EXISTS FOR (n:Medicament) REQUIRE n.id_metier IS UNIQUE;
CREATE CONSTRAINT substance_id_unique IF NOT EXISTS FOR (n:SubstanceActive) REQUIRE n.id_metier IS UNIQUE;
CREATE CONSTRAINT source_id_unique IF NOT EXISTS FOR (n:Source) REQUIRE n.id_metier IS UNIQUE;

CREATE INDEX maladie_nom IF NOT EXISTS FOR (n:Maladie) ON (n.nom);
CREATE INDEX symptome_nom IF NOT EXISTS FOR (n:Symptome) ON (n.nom);
CREATE INDEX medicament_nom IF NOT EXISTS FOR (n:Medicament) ON (n.nom);
CREATE INDEX substance_nom IF NOT EXISTS FOR (n:SubstanceActive) ON (n.nom);
CREATE INDEX source_titre IF NOT EXISTS FOR (n:Source) ON (n.titre);