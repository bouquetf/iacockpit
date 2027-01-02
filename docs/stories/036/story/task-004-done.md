# Tâche #004 - Story #036 · Vérifier la limite de références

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

Sous src/test/java/org/jaalon/iacockpit/project uniquement, InstructionTest.java, InstructionJourneyTest.java, InstructionRepository.java.

### Signatures / Structures

Réutiliser les objets Git temporaires de InstructionRepository et les contrats existants.

### Tests à implémenter

Au service prepare, accepter 16 références distinctes autorisées, vérifier les lectures, contenus, ordre demandé, SHA, journal et reprise. Refuser une demande de 17 distinctes avant lecture sans trace. Dans InstructionPackage, vérifier séparément la limite de demande et celle du manifeste instructions.yaml (16 valides et 17 déclarées avec demande valide réduite). Isoler chaque cause, vérifier le refus avant lecture documentaire, contrôler la borne du schéma réel.

### Critère de fin — tests verts

Depuis la racine, environnement isolé iac036 de build/iac036/cycle2.ps1 fast puis targeted après relecture favorable. PostgreSQL 17 jetable uniquement pour le parcours. Codes 0, XML frais sans omission ni erreur, zéro diagnostic nouveau et revue indépendante.
- .\gradlew.bat --offline --no-daemon --max-workers=2 compileJava compileTestJava checkstyleMain checkstyleTest :test --tests '*InstructionTest' --tests '*ProfileTest' --continue --warning-mode all
- .\gradlew.bat --offline --no-daemon --max-workers=2 :test --tests '*InstructionJourneyTest'

### Documentation

Reçu de cycle uniquement, aucun effet fonctionnel attendu.
