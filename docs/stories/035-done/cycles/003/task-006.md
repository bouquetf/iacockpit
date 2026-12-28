# Tâche 006 · Story 035

[Registre](missions.json) · [Suivi](suivi.md) · Base 0178e43

Le test historique s’arrêtait avant les mutations après application de deux migrations au lieu d’une depuis 1.3.0. Les deux assertions exigent désormais deux migrations et la version finale 1.5.0. Aucun changement de migration ni de contrat HTTP.

La commande Gradle de la fiche avec checkstyleTest, UpgradedMutationTest et FreshMutationTest a réussi en 58 s sous JDK 25. Les deux rapports XML privés de build/suite3/006 contiennent chacun 12 succès sans erreur, échec, omission ni erreur d’initialisation. Les données témoins, refus, concurrences, audit et rejeu sont contrôlés après migration. La revue de robustesse ne couvre pas une coupure réseau simulée. La sonde de profils sur base neuve et historique confirme la relecture après redémarrage.

- NFR: NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-005 NFR-Q-009

fix_backend fix035c3, qa_robustesse rev35c3 et qa_increment inc35c3. Avis favorables. Seules les lignes 81 et 82 de UpgradedMutationTest.java sont modifiées dans cette correction. Les commandes exactes de la consigne ont retourné 0, dont python -B tools/workflow.py --story 035. La suite finale de 005 confirme les 170 cas Java sans omission.

[Consigne validée](../../story/task-006-done.md) · Contenu préservé.
