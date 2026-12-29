# Reprise de 058 le 29 décembre 2026

Branche `story/058`, avance rapide de `0745fbc` à `0275a2f0bf7aa7f0bd9c60e13d36b46a8bba9886` après sauvegarde. Les 59 changements initiaux sont conservés, avec rapprochement à trois versions pour le guide. Politique `errors-v1`. Reprise après le cycle 003 à la demande du responsable.

Le responsable autorise le développement et les tests de 003 avant la qualification de 002 et les mesures sur témoins synthétiques en conteneurs sans réseau, avec consignation des tentatives bloquées et sans publication. Cette exception ne permet aucune activation sur les sources du dépôt. Les critères de clôture restent inchangés.

Le plan conserve les dépendances initiales. Les missions déclarées dans missions.json séparent la conversion (qual58, revue rob58), le contrôle de l’index (index58, revue trace58), l’audit et le bilan. Les tâches 001, 004 et 005 sont reprises des cycles antérieurs. Aucun hook installé.

## Contrôles sur la version corrigée

- `python -B tools/workflow.py --story 058 --missions docs/stories/058/cycles/004/missions.json` a validé le plan. Revue manuelle des NFR de la story historique sans correspondance automatique.
- `python -B -m unittest discover -s tools` a réussi 156 tests en 197,917 s. La première capture PowerShell a interrompu la restitution sur stderr. La reprise avec capture directe confirme le code 0.
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts` a réussi 16 tests en 1,206 s. Rapports privés locaux sous `build/cycle004/recheck-*.log`.
- `python -B tools/workspace_check.py --probe-gradle` renvoie 1. Profil, dépendances web, JDK 25, lanceur et démon Gradle valides. SDK et JVM Gradle dans l’IDE ainsi que les cinq plugins non attestés pour ce worktree.
- L’IDE connecté au projet principal ne remonte aucun diagnostic sur les six fichiers Python de la story via get_file_problems. Cette vérification ponctuelle ne remplace pas un export complet du worktree.
- Contre-épreuve avec la commande inspect, projet copié dans chaque conteneur sans réseau, options du SDK dans une configuration temporaire explicite. PyCharm termine deux fois avec le code 0, aucun défaut puis un PyUnusedLocalVariableInspection de niveau WEAK WARNING. IntelliJ termine deux fois avec le code 1, « 25 not found » malgré javac présent. Les journaux internes de ces quatre passages ne contiennent pas les marqueurs DNS recherchés. Ce contrôle ne démontre pas l’absence de tentative.
- `git diff --check` réussi. Aucun fichier indexé pour livraison. Aucun changement de hook, envoi distant ou déploiement.
