# Tâche 002 · Validée

[Critères et commandes](../../story/task-002-done.md) · [Missions](missions.json)

a352 fix_backend, r352 qa_robustesse et inc352 qa_increment favorables sur la révision locale 4. Dans src/main/resources/application.properties, Hibernate crée son propre mapper JSON. Aucun personnalisateur global détecté. ProjectResourceTest.java protège les dates textuelles et les profils. Aucun changement de migration.

Sous JDK 25 avec QUARKUS_HTTP_TEST_PORT=0, échec de démarrage avant correction (code 1, 34 s), tests Profile et Checkstyle verts (27 s), puis commandes du critère code 0 (Gradle 28 s, 14 tests sans omission, workflow avec association NFR manuelle). Voir build/reprise/002/{commands,diagnosis,hashes,results}.txt et after.log. Sur PostgreSQL jetable, refus sans mutation, perdant 412, SHA et rôles exacts, même transaction xmin et audit unique au rejeu confirment R-002, R-003, S-001 et Q-009. Pour R-001 et S-004, la panne et la recherche de marqueurs restent à contrôler sur le parcours complet. Catalogue simulé, base historique et redémarrage réservés à 003.

NFR-R-001 NFR-R-002 NFR-R-003 NFR-S-001 NFR-S-004 NFR-Q-009
