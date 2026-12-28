# Tâche 005 · Bascule qualifiée

Sur story/028 à 0745fbc, le coordinateur a réuni les preuves de la sonde existante et du lanceur sur une seule pile éphémère. Le contrôle increment028 puis la relecture indépendante review028 par qa_robustesse sont favorables pour 005 seule. Les 16 empreintes du cycle 003 correspondent. Pas de modification produit ni de tâche 002. Les durées individuelles ne sont pas attestées.

Le [suivi](suivi.md) relie les tentatives, les approbations et les empreintes exactes. Le [registre](missions.json) distingue les deux avis indépendants finaux livemain et livereview. Le plan de validation local de cette reprise est build/final028/demande.json (révision 9, hors qualification générale).

## Contrôles

- python -B tools/workflow.py --story 028, code 0, association NFR manuelle.
- Redémarrage de l’observateur, assemblage Gradle Java 25 et sonde Docker initiale repris de build/wave4/a5-jenkins.log, a5-package.log et a5-probe.log. Les reçus simulés ne prouvaient pas la bascule automatique.
- Depuis la racine isolée avec PYTHONPATH local et identifiants immuables des images, python -B build/final028/probe.py, check028.py, keep.py, integrity.py puis handoff.py avec les deux empreintes du suivi. Codes 0 à l’issue du montage avec bandeau. Les erreurs des premières sondes sont conservées dans le suivi.
- NFR-C-002, 003, 006, 007 et 008. Trois succès sur deux branches, maximum deux actifs et un par branche. Rejeu sans duplication. Mesures et seuils dans jenkins.log et capacity.jsonl. Aucun dépassement observé entre les bornes mesurées.
- NFR-C-010, 011, R-002, 003 et S-006. Les archives réellement validées avec Chromium et axe ont été déployées sans reconstruction. Les pièces invalides ont été refusées. Identité, maintien après arrêt, isolation des données et inventaire vide dans history.json et handoff.log. Les scans concurrents portent sur le rejeu après activation.

La tâche [005](../../story/task-005-done.md) est terminée localement. Le contrôle supplémentaire d’une interruption pendant le démarrage reste une piste. La tâche [002](../../story/task-002-done.md) est hors du mandat de reprise.
