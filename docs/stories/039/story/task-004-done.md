# Tâche #004 - Story #039 - Démontrer l’isolation de deux projets aux droits distincts

## Objectif

C1 et isolation interprojet. Le 404 croisé concerne deux projets du même propriétaire. Les refus simulés portent séparément sur un projet ou sur une catégorie entière. Les tests verts ne prouvent pas la sélection du droit propre à chaque projet pour le même acteur. Aucune fuite observée.

## Contexte

- NFR: NFR-S-001 NFR-S-003
- [Story 039](../story.md), [fiche B03](../validation/20261229-121449-7700bd5/B03.md), [qualité](../qualite.md)
- Constats : B03
- Dépend de : Aucune
- Priorité : P1
- Responsable : fix_droits
- Relecteur : qa_securite

## Prompt

Lire AGENTS.md et CONTRIBUTING.md. Confirmer la cause sur le candidat courant, limiter les changements aux tests en anglais, préserver les travaux existants. Aucun commit ni publication. Si un défaut produit apparaît, le documenter séparément.

### Fichiers concernés

Sous src/test/java/org/jaalon/iacockpit, modeling/ModelDraftResourceTest.java:52–74,132,178–193 et gateway/ReplayAssertions.java:16–43.

### Signatures / Structures

Conserver project(), post(String collection, String key, String body), snapshot(). Utiliser le double existant AuthorizationService et les identifiants UUID renvoyés par les créations.

### Tests à implémenter

Dans un seul test, créer deux projets synthétiques A et B et leurs brouillons. Pour un acteur constant, refuser exclusivement la lecture de Access.Item portant le ResourceId PROJECT de B via AuthorizationService.isAuthorized. Vérifier 201 puis 200 sur A pendant ce refus et 403 sur B en GET, POST et rejeu.

Comparer snapshot() avant et après les refus, vérifier absence de contenu du brouillon, ETag et Location, puis rétablir les droits et contrôler le rejeu sans doublon. Conserver le 404 croisé. Réinitialiser le double en fin de test.

### Critère de fin - tests verts

Depuis la racine isolée sous JDK 25 avec PostgreSQL jetable et dépendances web installées selon le cycle 001, exécuter `.\gradlew.bat --offline --no-build-cache -x installWeb test --tests '*ModelDraftResourceTest' --tests '*DefaultGatewayTest'`. Vérifier les XML, les cas négatifs et la réussite des suites ciblées. Partager le résultat, les compteurs et les limites avec qa_securite. Pour la clôture du lot, exiger une finale autorisée `.\gradlew.bat --offline --no-build-cache --rerun-tasks -x installWeb build` verte, sans omission ni assertion affaiblie. Aucune clôture pendant la planification.

### Documentation

Joindre les preuves au reçu de validation et signaler au responsable du guide 039 tout changement visible. Aucun changement de comportement prévu.

### Exemples d'API

Voir task-004-examples.http sur la pile de test isolée uniquement. Les droits sont préparés dans le test Quarkus.
