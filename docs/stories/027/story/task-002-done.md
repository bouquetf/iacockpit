# Tâche #002 — Story #027 — Tester la combinaison isolée

## Objectif
Achever la reprise des deux passages et garantir le même refus des références invalides avant allocation.

## Contexte
- Constats : B01 B02
- [B01](../validation/2026-12-24-2228-97325e7/B01.md) P0 et [B02](../validation/2026-12-24-2228-97325e7/B02.md) P1
- Nécessaire pour : Tâche #003
- Base 97325e7 et travail local. Reprise déjà consommée, attendre un nouveau mandat avant exécution.
- Relecteur : qa_robustesse
- Dépend de : Tâche #001
- Responsable : story_realisation
- Lire [story](../story.md), [conception](../conception.md), [qualité](../qualite.md) et [protocole](../non-fonctionnel.md). Appliquer C1 C2 C4 N1 N4.
- Respecter AGENTS.md et CONTRIBUTING.md, JDK 25, anglais pour code, commentaires, tests et commits. Aucun commit ni publication.

## Prompt

### Fichiers concernés
Fichiers autorisés : ci/ dont registre, configuration, snapshot, courtier, Jenkinsfile, runner, documentation et tests.

Ajouter cible optionnelle de confiance et migration SQLite conservant les tentatives. Dédupliquer avec la cible. Appliquer le point 2 de conception, protocole 027 distinct, deux passages sur contenu distinct, archives séparées sous le même build. Vérifier parents, empreintes et relecture. Tests Git jetables de conflit, avance rapide, cible déplacée, compatibilité séparée et incompatibilité combinée. Aucun accès en écriture au dépôt source.

| Fichier | Action | Description |
|---|---|---|
| ci/evidence.py, ci/broker.py | Compléter | Reprise exclusive |
| ci/source.py, ci/jenkins/Jenkinsfile | Aligner | Admission avant allocation |
| ci/test_broker.py, ci/test_cluster.py, ci/test_ci.py | Étendre | Interruptions et parité des deux modes |

### Signatures / Structures
Conserver les acquis de la combinaison et de SQLite v5. Dans recover(self) et recover_evidence(folder, row, *, agent=None), traiter aussi les dossiers sans premier manifeste après arrêt confirmé ou au démarrage exclusif. Le manifeste fait foi. Ne reconstruire que si la tentative et le passage sont établis. Aligner TARGET_REF et TARGET_SHA sur valid_ref(value) et valid_sha(value).

### Tests à implémenter
- B01. Dans CombinedTests après finish_source(), combined-quick et libération, interrompre combined/java.json.pending puis reprendre deux fois. Répéter côté source, aux étapes intermédiaires, après renommage avant référencement et avant le premier manifeste. Exiger BLOCKED stable, zéro résidu ordinaire, archive validée intacte, contenu inconnu préservé et liens refusés. Vérifier le rejeu et les substitutions champ par champ sans faux succès, accès croisé ni secret témoin. Relire à 80 et 120 colonnes.
- B02. Comparer les résultats Python et Jenkins sur cluster jetable en metadata et build avec SHA synthétique valide. Accepter une branche distincte valide et le couple absent. Refuser avant allocation refs/heads/a..b, segment vide ou caché, suffixe .lock, point final, cible égale à la source, paire incomplète et SHA invalide.
- Python 3.13, Gradle 9.9.4, Jenkins jetable, données synthétiques, 4 CPU, 8 Gio et 10 Gio temporaires par runner. Arrêter à saturation. Sonde N4 sur trois demandes, deux branches et reprise, détection sous 60 s hors arrêt, une exécution par branche au plus, deux au total, 30 min cumulées maximum par tentative. Relever les temps de collecte en ms.
- Ajouter depuis la racine `python -B -m unittest ci.test_cluster`. Exiger le code 0 pour chaque commande et joindre preuves avant et après, compteurs, dispersion et nettoyage.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, exécuter `python -B -m unittest ci.test_build ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks` et `python -B tools/workflow.py`. Aucun test désactivé ni régression. Vérifier les seuils ciblés du protocole, documenter comportement observable et limites pour story-docs. Le coordinateur seul renomme après revue.

### Documentation
Compléter ci/README.md sur la reprise et les refus avant allocation. Transmettre à story-docs les limites du rejeu et la proposition de clé pour ADR 002. Renommage en task-002-done.md réservé au coordinateur après tests verts et revue indépendante.
