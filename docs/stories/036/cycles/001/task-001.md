# Reçu 001 · Préparation rejouable

Base a9f96ce, candidat cb89bf6984282545fc5b93efb480a94bc57048e47764dcdf9ba3314ef522e393. Contextes vierges, modèles non exposés. a1 fix_backend 00 h 10–15, r1 story_relecture 00 h 15–16, i1 qa_increment 00 h 15–17, intégration par le coordinateur 00 h 18–19. Attribution spécialisée selon prompt, voir suivi.md. Git en lecture seule dans la cible. Aucun changement de .idea ni d’interface publique.

## Réalisation
Le profil seul ne permettait pas de retrouver une lecture passée. InstructionService prépare, reprend et consulte le journal par projet et tentative. GitProfiles et ProfileManifest fournissent les primitives bornées à InstructionPackage. InstructionEntry et V1.7.0__instruction_journal.sql conservent les chemins ordonnés et le SHA, sans le texte. instructions.schema.json valide le manifeste. Tests InstructionTest, InstructionRepository, InstructionJourneyTest et UpgradedMutationTest. Ces onze fichiers sont les seules écritures produit. Conserver les objets Git approuvés. Pour le guide, voir conception.md, chemins ASCII de 255 caractères maximum et texte UTF-8 limité à 16 Kio par fichier. Pas d’écran, ni d’exécution d’agent.

## Preuves
Commandes exactes de ../../story/task-001-done.md depuis la racine, via build/iac036/run.ps1 fast puis targeted. JDK 25.0.5.1, Gradle 9.9.4. Rapports XML JUnit et journaux locaux sous build/iac036.
- CA1 et CA2, iac036-fast-cc6cc0fc, code 0 en 75 s, 36 tâches exécutées. 19 InstructionTest et 13 ProfileTest sans échec, erreur ni omission. Huit rapports Checkstyle couvrent 103 fichiers sans diagnostic. Avertissements de dépendances Vert.x, accès natif et paquets répartis.
- CA1 à CA3, iac036-targeted-89df93ae, code 0 en 46 s, 5 tâches exécutées et 23 à jour. 1 InstructionJourneyTest, 12 UpgradedMutationTest et 25 ProjectResourceTest sans échec, erreur ni omission. Vraies lectures Git dans un dépôt bare synthétique éphémère, substitution CDI du fournisseur d’identité et injection du catalogue de test. Transactions distinctes, sans redémarrage du processus. Base PostgreSQL 17 jetable arrêtée.
- NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-S-007. Accès contrôlés par la passerelle, refus sans journal partiel, deux projets isolés, chemins ordonnés au SHA A constatés, marqueur absent du journal, des erreurs vérifiées et des XML ciblés.
- NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005. A demeure après passage à B, deux reprises identiques, deux préparations concurrentes pour une seule trace, conflit 409 si ordre divergent, refus si révocation ou dépôt absent.
- NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009. Compilation et style réussis. Relecture favorable, responsabilités résolution et transaction séparées, réemploi des primitives, pas de hiérarchie spéculative. Borne de 16 répétée dans schéma et Java, test à 16 facultatif. Aucun module ajouté, vérification du graphe à confirmer en audit. Aucune reprise corrective.
- NFR-W-001 NFR-W-002 NFR-W-003 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008 NFR-W-009. Matrice figée et traçabilité manuelle du format historique, aucun nouveau seuil métier, contrôles ciblés acquis, suites globales et vérification finale réservées à l’audit. Antériorité du script 035 consignée en préparation.

Clôture locale du prompt sans exemple HTTP après tests verts. Aucun verdict de story anticipé.
