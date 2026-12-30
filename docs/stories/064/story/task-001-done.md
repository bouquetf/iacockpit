# Tâche #001 - Story #064 — P1 Sauvegarde contrôlée sur le poste

- Responsable : story_realisation
- Relecture : story_relecture
- Dépend de : aucune
- NFR: NFR-A-001 NFR-A-004 NFR-E-001 NFR-S-002 NFR-S-004 NFR-S-006 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-C-010 NFR-C-011

## Objectif et contexte

Livrer les cinq critères de [064](../story.md) en un incrément utilisable. Lire [conception](../conception.md), [matrice](../qualite.md), [seuils](../non-fonctionnel.md), AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et messages de commit en anglais, guides en français, JDK 25. Aucun commit ni publication.

## Prompt et fichiers autorisés

- tools/recovery.py
- tools/recovery_store.py
- tools/recovery_postgres.py
- tools/deploy_local.py
- tools/test_deploy_local.py
- tools/test_recovery.py
- tools/recovery_drill.py
- docs/guides/deploiement-local.md

Créer la CLI Python locale de capture et restauration avec la bibliothèque standard. Séparer stockage et accès PostgreSQL si utile. Utiliser les identités Docker locales et le verrou de deploy_local, sans changer l’approbation ni le plan seul. Remplacer le simple contrôle de liste avant mise à jour par la restauration contrôlée et la vérification des sources couvertes dans la configuration candidate. Refuser les montages ou schémas inconnus. Préserver le précédent état vérifié. Réserver la bascule personnelle complète à #065.

## Tests à implémenter

Unitaires sur refus, empreintes, interruption, incompatibilités, confidentialité, commande de mise à jour bloquée. Recette réelle distincte de la découverte unitaire sur postgres:17 hors réseau, conteneurs nommés iac064 avec suffixe unique, sans port publié. Créer les tables avec les migrations applicables, deux projets liés à une action, état, planification et historique. Vérifier la concurrence, restauration, fichiers, redémarrage, interruption de B puis nettoyage de TEST jetable et récupération de A. Contrôler les ressources et libérer uniquement les créations identifiées de la recette. Données synthétiques exclusivement. Aucun service réel ni accès au répertoire personnel dans les tests.

## Critère de fin — tests verts

Depuis la racine, python -B -m unittest discover -s tools -p test_recovery.py puis python -B -m unittest discover -s tools -p test_deploy_local.py et python -B tools/workflow.py --story 064. Après relecture favorable uniquement, le coordinateur lance python -B tools/recovery_drill.py. Exiger zéro échec, aucune omission, seuils et preuves de la matrice. Clôture par le coordinateur seul.

## Documentation

Actualiser la procédure technique du guide de déploiement. Transmettre les commandes et limites de récupération sur poste vierge pour story-docs sur GO. Aucun changement de contrat HTTP.
