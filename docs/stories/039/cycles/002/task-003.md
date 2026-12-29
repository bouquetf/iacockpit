# Migration Flyway

a3, fix_backend. Seul UpgradedMutationTest.java change. L’ancien contrôle interrompait l’initialisation après trois migrations au lieu de deux. Le test exige maintenant 1.6.0, les trois migrations, la colonne document en JSONB et une table vide, avec préservation des assertions historiques. r3 confirme le contrôle du schéma isolé et du rejeu. Les 12 exécutions historiques, dont les dix répétitions du conflit, passent.

Branche story/039, base 7700bd5, candidat f839b680. Sous JDK 25 avec PostgreSQL jetable, commande groupée gradlew.bat --offline --no-build-cache -x installWeb test avec --tests sur ActionResourceTest, ProjectResourceTest, ModelDraftResourceTest, UpgradedMutationTest et DefaultGatewayTest. 115 tests réussis, aucune omission, code 0 en 47 secondes. Voir build/039-integration2.log, build/039-integration2-xml et [suivi](suivi.md) pour le résultat global. Activité tracée par le [registre](missions.json), durée par agent non mesurée.
Finale autorisée en révision 7. Build complet réussi, 195 tests, aucun échec ni omission. Prompt clôturé sous task-003-done.md après contrôle de son empreinte. Les exemples 002 et 004 suivent le même renommage.
