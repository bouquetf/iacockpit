# Tâche 002 · Ouverte

Candidat local story/058 sur 0745fbc, cycle 002. Mandats [registre](missions.json), modèle non communiqué.
a2 fix_outillage depuis 2026-12-27 14:00:45, délai jusqu’au reçu 880 s (attente incluse).
r2 qa_robustesse depuis 2026-12-27 14:09:45, délai jusqu’au reçu 339 s (attente incluse).

B02. Le guide docs/guides/workflow.md documente le démarrage natif local et les contrôles complémentaires. Six SARIF réels code 0 après échec des CLI au cycle précédent. JVM sans module omet les alertes, avec module JDK 25 les quatre alertes du témoin défectueux concordent avec IntelliJ. Python reproduit PyUnusedLocalVariableInspection WEAK WARNING. Empreintes contrôlées. Les deux moteurs ont tenté des accès réseau bloqués. Suspension imposée par le protocole. Matrice des langages et trois séries à froid et à chaud manquantes. Contrôle avant commit suspendu. Aucune publication. Lors de l’inventaire une erreur de guillemets a démarré deux binaires dans un conteneur vide sans réseau, sans montage, arrêté et retiré. Voir build/wave2/a2-summary.log.
NFR-S-006, C-008. Aucun accès externe réussi observé dans les conteneurs. Couverture et performance non qualifiées. Relecture défavorable à l’activation. Détails et commandes dans build/wave2/a2-native-*.log, a2-check.log, idea/evidence.json. IntelliJ inspect.bat sur les copies clean et fault avec Project_Default.xml, codes 0. python -B tools/workflow.py --story 058, python -B -m unittest discover -s tools, python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts codes 0, build/wave2/status2.log. 16 tests de boucle réussis, contrôle POSIX complémentaire dans posix.log. Risque CI indépendant sur les omissions par plateforme.

[Prompt](../../story/task-002-done.md)
