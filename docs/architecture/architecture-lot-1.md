# Architecture du Lot 1 - Socle IACockpit

## Pile Technologique
- **Framework** : Quarkus 3.40.2 (LTS)
- **Langage** : Java 25
- **Base de données** : PostgreSQL 17
- **Migrations** : Flyway
- **Gestionnaire de build** : Gradle 9.9.4
- **Conteneurisation** : Docker / Docker Compose

## Démarrage et Commandes

### Développement Local (avec Quarkus Dev Services)
```powershell
.\gradlew.bat quarkusDev
```
Nécessite Docker pour le démarrage automatique de PostgreSQL.

### Exécution des Tests
```powershell
.\gradlew.bat test
```

### Déploiement Local (Compose)
```powershell
# Build de l'application
.\gradlew.bat build -x test

# Lancement des services
docker compose up --build --wait
```
L'application est accessible sur `http://localhost:8080`.
La santé de l'application peut être vérifiée sur `http://localhost:8080/q/health/ready`.

## Configuration
Les variables d'environnement suivantes sont supportées (et configurées par défaut dans `compose.yaml`) :
- `QUARKUS_DATASOURCE_JDBC_URL` : URL JDBC de la base de données.
- `QUARKUS_DATASOURCE_USERNAME` : Utilisateur de la base de données.
- `QUARKUS_DATASOURCE_PASSWORD` : Mot de passe de la base de données.

## Migrations Flyway
Les migrations se situent dans `src/main/resources/db/migration`. Elles sont appliquées automatiquement au démarrage de l'application (`quarkus.flyway.migrate-at-start=true`).

## Identité et Passerelle

### Acteur Local (`LocalActorProvider`)
L'identité de l'utilisateur actuel est fournie par le serveur et non par le client.
En local, elle est configurée via :
- `iacockpit.local-actor.id` (Défaut : `local-admin`)
- `iacockpit.local-actor.name` (Défaut : `Local Administrator`)

Cette abstraction permet de garantir que l'identité ne peut pas être usurpée via des en-têtes HTTP ou des champs JSON par le client.

### Passerelle de Sécurité (`SecurityGateway`)
Tous les accès aux ressources métier doivent passer par la `SecurityGateway`.
Elle impose une vérification via `AuthorizationService`.
Par défaut, `DenyAllAuthorizationService` bloque tout accès non explicitement autorisé.

## OpenAPI
La spécification OpenAPI est disponible sur `http://localhost:8080/q/openapi?format=json`.
