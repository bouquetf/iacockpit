# Tâche #005 - Story #036 · Contrôler les modes Git du manifeste

## Objectif

Lever la réserve de couverture de l’[audit 002](../validation/20261230-0100-a9f96ce/avis.md) sur CA1–2, SKL-01.

## Contexte

- NFR: NFR-Q-001 NFR-Q-006 NFR-Q-009
- Responsable : story_realisation
- Relecteur : qa_couverture
- Dépend de : Aucune
- Lire [story](../story.md), [conception](../conception.md), [matrice](../qualite.md), [stratégie](../non-fonctionnel.md), AGENTS.md et CONTRIBUTING.md.

## Prompt

Tests uniquement, sérialiser 004 puis 005. JDK 25, code, tests, commentaires et messages de commit en anglais. Conserver les assertions antérieures. Documenter tout défaut, sans correction produit ni affaiblissement. Aucun raccordement de session, Git projet en lecture seule.

### Fichiers concernés

Sous src/test/java/org/jaalon/iacockpit/project uniquement, InstructionRepository.java, ProfileTest.java.

### Signatures / Structures

Réutiliser les objets Git temporaires de InstructionRepository et les contrats existants.

### Tests à implémenter

Avec le catalogue et GitProfiles réels, créer trois révisions du dépôt nu synthétique au même blob YAML valide pour profile.yaml. Accepter et sélectionner les modes 100644 et 100755, refuser le lien 120000. Vérifier le signal rejected et les révisions proposées, sans dépendre des permissions Windows. Prouver que le mode seul explique le refus.

### Critère de fin — tests verts

Depuis la racine, environnement isolé iac036 de build/iac036/cycle2.ps1 fast puis targeted après relecture favorable. PostgreSQL 17 jetable uniquement pour le parcours. Codes 0, XML frais sans omission ni erreur, zéro diagnostic nouveau et revue indépendante.
- .\gradlew.bat --offline --no-daemon --max-workers=2 compileJava compileTestJava checkstyleMain checkstyleTest :test --tests '*InstructionTest' --tests '*ProfileTest' --continue --warning-mode all
- .\gradlew.bat --offline --no-daemon --max-workers=2 :test --tests '*InstructionJourneyTest'

### Documentation

Reçu de cycle uniquement, aucun effet fonctionnel attendu.
