# Tâche #004 - Story #001 : Interface locale confirmée et parcours de bout en bout

## Objectif

Livrer une interface React/TypeScript locale qui utilise le client généré depuis OpenAPI, permet de créer/consulter/modifier projets et actions, et ne confirme une écriture qu’après son enregistrement effectif. Valider le parcours E2E et intégrer les ressources web compilées à l’application Quarkus servie par Compose.

## Contexte

- Story #001 : `docs/stories/001/story.md`
- Dépend de : tâches #001, #002 et #003
- Aligné sur : `docs/specification/specification.md` (parcours écrit local et succès confirmé) et `docs/reference/specification-cockpit-local.md` (React/TypeScript, client OpenAPI généré, Quarkus sert le frontend compilé, Playwright)
- L’API et ses opérations sont définies par les tâches #002/#003 ; ne duplique pas leurs règles métier dans le navigateur.

## Prompt

Crée un client React/TypeScript servi sur la même origine que l’API, sans accès direct à PostgreSQL ni appel métier hors API. Le client TypeScript doit être généré à partir du document OpenAPI exposé par Quarkus et utilisé par l’interface ; ne maintiens pas un second client HTTP manuel.

L’interface doit permettre de créer deux projets, de consulter leurs actions, de créer/modifier une action et de retrouver les identifiants/états après rechargement. Toute mutation présente un état d’attente, puis un succès uniquement après réponse API confirmant l’enregistrement. En cas d’échec ou de conflit `412`, afficher les données confirmées et l’erreur, conserver la saisie non enregistrée et ne pas afficher de succès.

### Fichiers concernés

| Fichier | Action | Description |
|---------|--------|-------------|
| `web/package.json`, `web/package-lock.json`, `web/tsconfig.json`, `web/vite.config.ts` | Créer | Application React/TypeScript/Vite, scripts reproductibles et versions verrouillées. |
| `web/src/**` | Créer | Écrans de liste/détail projet, formulaires projet/action, affichage des états et confirmation d’écriture. |
| `web/src/generated/**` | Générer | Client TypeScript depuis le contrat OpenAPI Quarkus ; régénération reproductible, pas de modifications manuelles des fichiers générés. |
| `web/tests/**`, `web/playwright.config.ts` | Créer | Tests de composants/états d’erreur et tests Playwright sur l’application servie localement. |
| `Dockerfile`, `compose.yaml` | Modifier | Construire le frontend dans une étape Node verrouillée, copier le build statique dans l’image Quarkus et servir UI/API sur la même origine locale. |
| `build.gradle.kts` | Modifier | Lier le build des ressources frontend à la construction de l’image/application si nécessaire, sans rendre les tests backend dépendants d’un serveur frontend permanent. |
| `docs/guides/gestion-projets-actions.md` | Modifier | Compléter les parcours UI, confirmations, erreurs et démarrage local complet. |

### Signatures / Structures

- Utiliser React, TypeScript, Vite et TanStack Query comme références de la pile du MVP. Verrouiller les versions npm et utiliser le générateur OpenAPI `typescript-fetch` ou un générateur TypeScript équivalent maintenu et reproductible.
- Ajouter un script `generate:api` qui lit OpenAPI de l’application depuis `/q/openapi?format=json` et régénère `web/src/generated/`. Le CI/build doit pouvoir vérifier que le client généré correspond au contrat ; ne pas utiliser silencieusement une spécification périmée.
- Créer une couche UI qui consomme les opérations typées de ce client et invalide/recharge les projections après succès confirmé. Chaque modification fournit l’ETag courant via `If-Match` et une nouvelle clé `Idempotency-Key`.
- Ne pas envoyer d’identité/acteur choisi par le navigateur ; les lectures et écritures restent médiées par le serveur et la passerelle.
- Configurer Playwright avec une base URL locale, des sélecteurs accessibles et des données de test uniques. Le test doit utiliser l’application et PostgreSQL Compose réels pour le parcours persistant ; un test séparé peut simuler `412` ou une panne API.
- L’image Compose finale garde exactement deux services (Quarkus avec UI et API, PostgreSQL), écoute seulement sur loopback, et conserve les données après redémarrage sans `down -v`.

### Tests à implémenter

- Tests frontend : rendu accessible des projets/actions, validations de formulaire, états chargement/succès/erreur, et absence de confirmation de succès avant réponse serveur.
- Tester un échec réseau et un conflit `412` : conserver la saisie locale, afficher ce qui est confirmé et ne pas masquer la possibilité de reprendre.
- Parcours Playwright réel : créer deux projets, créer une action dans chacun, modifier l’état d’une action, recharger la page et vérifier les noms, UUID stables et états réellement enregistrés.
- Vérifier qu’une action ayant un lien secondaire est montrée dans les deux contextes sous le même UUID et qu’elle n’est pas dupliquée dans un contexte.
- Vérifier le build local distribué : Compose construit et sert la SPA et l’API sur le même port, les routes UI fonctionnent après rechargement direct et PostgreSQL garde les données après redémarrage des conteneurs.
- Faire échouer le contrôle du client généré si le document OpenAPI change sans régénération ; conserver les tests backend existants.

### Critère de fin — tests verts (obligatoire)

Depuis la racine du dépôt :

1. `npm --prefix web ci`
2. `.\gradlew.bat test`
3. Dans un terminal séparé, lancer `.\gradlew.bat quarkusDev` et attendre que `/q/openapi?format=json` réponde ; garder ce backend disponible pendant la génération.
4. `npm --prefix web run generate:api`, puis `npm --prefix web run check`, `npm --prefix web run test` et `npm --prefix web run build`.
5. Arrêter le serveur de développement, puis exécuter `docker compose config --quiet`, `docker compose up --build --wait` et `npm --prefix web run test:e2e`.
6. `docker compose down` sans `-v`, relancer `docker compose up --build --wait` et confirmer dans l’interface que les données du parcours E2E persistent.
7. Aucun test désactivé/supprimé. Après tous les contrôles verts, renommer `task-004.md` en `task-004-done.md`. Ne pas renommer en cas d’échec.

### Documentation

Compléter `docs/guides/gestion-projets-actions.md` avec les parcours d’interface, le comportement en cas de conflit/échec, les commandes de génération OpenAPI et les étapes de démarrage/reprise locale. Vérifier que l’application est accessible sur `http://localhost:8080` et que la base n’est pas exposée sur un port hôte.
