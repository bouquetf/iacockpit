# Tâche #001 - Story #001 : Créer et retrouver projets et actions

## Objectif

Créer le socle exécutable du MVP : application Quarkus, PostgreSQL avec migrations Flyway, Docker Compose et fondation obligatoire de la passerelle. Cette tâche ne livre pas encore les opérations métier projet/action.

## Contexte

- Story #001 : `docs/stories/001/story.md`
- Dépend de : aucune tâche
- Nécessaire pour : tâches #002, #003 et #004
- Aligné sur : `docs/specification/specification.md` (architecture du lot 1) et `docs/reference/specification-cockpit-local.md` (pile Quarkus/PostgreSQL/Flyway, passerelle et exploitation)
- Le dépôt ne contient actuellement qu’un projet Gradle Java/JUnit sans application. Vérifier la compatibilité effective du wrapper Gradle et du JDK avec la version Quarkus retenue ; mettre à jour et épingler le minimum nécessaire plutôt que supposer la compatibilité.

## Prompt

Implémente le socle de l’application sans réaliser les fonctionnalités projet/action des tâches suivantes.

### Fichiers concernés

| Fichier | Action | Description |
|---------|--------|-------------|
| `build.gradle.kts`, `settings.gradle.kts`, `gradle/wrapper/*` | Modifier | Configurer Quarkus et ses dépendances, conserver un build racine simple et épingler les versions compatibles. |
| `src/main/java/org/jaalon/iacockpit/**` | Créer | Organiser les packages du monolithe modulaire, dont `gateway`, `audit` et `project`/`action` réservés aux tâches suivantes. |
| `src/main/resources/application.properties` | Créer | Configuration Quarkus, datasource PostgreSQL, Flyway, OpenAPI et contrôles de santé. Aucun secret de production ne doit être commis. |
| `src/main/resources/db/migration/**` | Créer | Migration initiale et emplacement/versionnement des migrations SQL. |
| `src/test/java/org/jaalon/iacockpit/**` | Créer | Tests du démarrage, de la configuration, des migrations et des primitives de passerelle. |
| `Dockerfile`, `compose.yaml` | Créer | Deux services locaux : application Quarkus et PostgreSQL sur volume persistant. L’application est publiée uniquement sur `127.0.0.1`; la base n’expose pas de port hôte par défaut. |
| `docs/architecture/architecture-lot-1.md` | Créer | Décrire démarrage, ports, variables de configuration, migrations, identité locale, passerelle et commandes de vérification. |

### Signatures / Structures

- Utiliser le package de base `org.jaalon.iacockpit` et un monolithe Quarkus modulaire, sans créer de worker séparé.
- Fournir un point d’entrée de passerelle applicatif commun aux ressources métier. Les prochains endpoints ne doivent pas accéder directement aux dépôts sans contrôle de cette passerelle.
- Fournir une abstraction d’identité locale côté serveur (`LocalActorProvider` ou équivalent). L’acteur vient du contexte/configuration serveur, jamais d’un champ JSON ou d’un en-tête librement fourni par le client. Garder l’abstraction remplaçable dans les tests pour vérifier des acteurs distincts.
- Prévoir une politique d’autorisation par ressource/opération applicable aux lectures, listes, écritures et références. Les tâches #002 et #003 brancheront les permissions métier ; ne pas créer de fausse autorisation permissive pour remplacer les contrôles.
- Publier OpenAPI et des réponses d’erreur cohérentes au format `application/problem+json`. Ajouter les extensions Quarkus REST, Bean Validation, SmallRye OpenAPI, JDBC PostgreSQL, Flyway et Quarkus Test nécessaires, avec versions compatibles épinglées.
- Fournir une route de santé readiness accessible au test Compose. L’application démarre après disponibilité de PostgreSQL et les migrations Flyway sont appliquées automatiquement.
- Compose doit conserver les données dans un volume nommé ; l’arrêt/redémarrage des services ne doit pas supprimer le volume.

### Tests à implémenter

- Test Quarkus de démarrage et de disponibilité de l’application, avec la base de test PostgreSQL réellement utilisée par les tests.
- Vérifier qu’une migration Flyway est appliquée une seule fois et que le contexte applicatif démarre sur le schéma résultant.
- Tester l’abstraction d’acteur : un identifiant envoyé par le client ne peut pas remplacer l’acteur fourni par le serveur ; les tests peuvent injecter un autre acteur.
- Tester que la passerelle requiert une décision d’autorisation pour une opération sur une ressource (pas de chemin de contournement direct).
- Valider la configuration Compose et vérifier le redémarrage de l’application avec le même volume PostgreSQL.

### Critère de fin — tests verts (obligatoire)

Depuis la racine du dépôt :

1. `.\gradlew.bat test`
2. `docker compose config --quiet`
3. `docker compose up --build --wait`, puis vérifier `http://localhost:8080/q/health/ready` et l’absence d’erreur de migration.
4. `docker compose down` sans option `-v` ; ne jamais supprimer le volume persistant dans le cadre de cette tâche.
5. Aucun test désactivé/supprimé ; aucune fonctionnalité projet/action hors du socle n’est requise.
6. Après succès des vérifications, clôturer le prompt en renommant `task-001.md` en `task-001-done.md`. Ne pas le renommer si une vérification échoue.

### Documentation

Créer `docs/architecture/architecture-lot-1.md` avec les versions retenues, les commandes depuis la racine Windows/PowerShell, les variables configurables, le fonctionnement de Flyway, la frontière de confiance de l’acteur local et les responsabilités de la passerelle.
