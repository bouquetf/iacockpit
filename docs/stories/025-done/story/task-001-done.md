# Tâche #001 - Story #025 — Suivre une tentative locale de bout en bout

## Objectif et contexte
Premier incrément vertical autonome sur #001 intégrée. Lire ../story.md, ../qualite.md, ../conception.md et ../non-fonctionnel.md. Appliquer AGENTS.md et CONTRIBUTING.md, anglais pour code, tests, commentaires et commits. Aucun commit ni renommage par l’auteur.

## Prompt
Construire un service CLI autonome Python 3.13 stdlib installé dans un clone de confiance. Exemple de configuration externe sans secret, commandes de surveillance, consultation texte sans couleur, arrêt, relance liée et mesure. Séparer lecture Git, file SQLite et exécution Docker bornée sur métadonnées uniquement. Centraliser l’autorisation exacte y compris reprise et relance. Ignorer la configuration soumise, ne jamais lancer le code candidat. Une tentative automatique unique par dépôt, branche et SHA. Reprendre après interruption sans perdre l’historique.
Tester concurrence, refus, redémarrage entre détection et traitement, relance, expiration, deux commits sur dépôt jetable et absence d’effets sur le clone. Fournir un banc reproductible CI-1 et guide technique ci/README.md. Pas de build #026.

## Fichiers autorisés
ci

## Critère de fin — tests verts
python -m compileall -q ci et python -m unittest discover -s ci -v, puis sonde réelle isolée.
Aucun test supprimé ou désactivé. Recette complète selon qualite.md en validation. Transmettre commandes, limites et effets à story-docs. Le parent renomme en task-001-done.md après contrôles et revue.
