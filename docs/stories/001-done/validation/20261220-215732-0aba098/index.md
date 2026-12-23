# NO GO — Reprise ciblée B13

20 décembre 2026, 21 h 57–22 h 04, story 001, branche story/001-projets-actions, base master 494158b, HEAD 0aba098 avec travail local. [Audit complet](../20261220-214216-0aba098/index.md), [mandats](missions.json). Demande limitée aux six diagnostics B13. B18 demeure un prérequis de clôture. Les autres conclusions restent celles de l’audit complet, sans revalidation.

- Cause stable : ide.profile.coverage
- Cause stable : ide.persistence.resolution

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B18](B18.md) | P0 | contrôle bloqué | fix_outillage | Aucune | Attester Project Default |
| [B13](B13.md) | P1 | contrôle bloqué | fix_outillage | [B18](B18.md) | Charger les dialectes et résoudre actor_id |

## Reçu

f1 et f2 fix_outillage, r1 et r2 qa_statique en relecture indépendante, deux passes entre 21 h 59 et 22 h 04, modèles et coûts non exposés. Le coordinateur a vérifié la configuration et les diagnostics. Ajout de .idea/sqlDataSources.xml et modification hors index de .idea/sqldialects.xml déjà indexé par l’utilisateur. Aucun accès aux données de production. Aucune modification du schéma, du code ou des tests. UI et comportement applicatif sans changement.

| Contrôle | Résultat |
|---|---|
| XML, portée JSON, UUID, chemins, git diff --check | 0, relecture favorable, notifications LF/CRLF |
| .\gradlew.bat build --warning-mode all, Java 21, Gradle 9.9.4 | 0 deux fois, 17 tâches à jour sur 18, pas de nouveau décompte de tests. build/validation/b13-final.log |
| IntelliJ get_file_problems errorsOnly=false | 1 erreur, 5 avertissements, zéro faible avant et après chaque passe. XML sans diagnostic. [Dernier relevé](diagnostics.json) |
| list_database_connections | Une connexion JDBC, aucune source DDL chargée, version et profil effectif non attestés |

Réemploi 040 pour B18 et 046 pour B13, après 040. Aucune tâche nouvelle. Les autres tâches de l’audit complet restent inchangées. Aucun commit.
