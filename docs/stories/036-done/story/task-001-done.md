# Tâche #001 - Story #036 · Résoudre et journaliser une préparation rejouable

- NFR: NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-S-007 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-W-001 NFR-W-002 NFR-W-003 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008 NFR-W-009
- Responsable fix_backend. Relecture story_relecture. Sans dépendance ouverte.
- Lire ../story.md, ../conception.md, ../non-fonctionnel.md, ../qualite.md, AGENTS.md et CONTRIBUTING.md. JDK 25, code, tests, commentaires et messages de commit en anglais. Aucun Git en écriture dans le projet.

## Réalisation
Livrer en une tranche transactionnelle les CA1–3 et SKL-01. Respecter le contrat de conception. Ajouter un service CDI de préparation (projet UUID, tentative UUID, étape et liste de chemins) retournant le contexte, de reprise et de consultation du journal expurgé. Le journal doit rester consultable sous droits courants sans dépendre de HEAD. Aucun endpoint ni exécution. Réutiliser GitProfiles, ProfileCatalog et les contrôles du projet. Protéger les lectures et la transaction, éviter les doublons en concurrence. Aucun changement de profil #035. Migration additive, vérifier nombre et version ainsi que la table après montée de version.

Chemins autorisés
- workspace/src/main/java/org/jaalon/iacockpit/project
- workspace/src/main/resources
- src/main/resources/db/migration/V1.7.0__instruction_journal.sql
- src/test/java/org/jaalon/iacockpit/project
- src/test/java/org/jaalon/iacockpit/gateway/UpgradedMutationTest.java

## Tests et critère de fin
Créer InstructionTest pour les contrôles courts CA1–2, InstructionJourneyTest pour le parcours complet Git synthétique et PostgreSQL CA1–3. Couvrir les cas de la matrice et les refus NFR, l’observation des seules lectures prévues, deux paquets, changement du dépôt pendant la lecture, reprise depuis l’état durable après fin de transaction, deux projets et concurrence. Utiliser uniquement des fixtures temporaires iac036, aucun commit ni indexation dans un dépôt de travail. Ne pas modifier de test historique hors montée de version.
- Depuis la racine, .\gradlew.bat --offline --no-daemon --max-workers=2 compileJava compileTestJava checkstyleMain checkstyleTest :test --tests '*InstructionTest' --tests '*ProfileTest' --continue --warning-mode all
- Après avis favorable, avec environnement isolé fourni par le coordinateur, .\gradlew.bat --offline --no-daemon --max-workers=2 :test --tests '*InstructionJourneyTest' --tests '*UpgradedMutationTest' --tests '*ProjectResourceTest'
- Tests verts, rapports contrôlés, aucune régression, revue indépendante. Le coordinateur seul renomme après succès. Décrire le paquet, la conservation de la révision et les limites dans le reçu pour story-docs sur GO.
