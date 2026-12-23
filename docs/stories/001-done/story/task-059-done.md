# Tâche #059 - Story #001 : Refuser les opérations sans autorisation explicite

## Objectif
Corriger la politique réelle qui accepte toute paire pour l’acteur configuré. Préserver les contrôles de propriété et de rejeu des tâches #006 et #017.

## Contexte
- Story #001 : [Projets et actions](../story.md) C4
- Constats : M35
- Fiche : [M35](../validation/20261221-161835-a9341fc/M35.md) - P1
- Responsable : fix_droits
- Relecteur : qa_securite
- Dépend de : Aucune
- Référence a9341fc avec état local et [seuils du cycle 011](../cycles/011/qualite.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger code, commentaires, exemples de code, tests et messages de commit en anglais. Conserver les explications fonctionnelles en français et préserver les historiques.

Écrire d’abord un contre-test avec la politique de production sans simuler AuthorizationService. Limiter les droits de l’acteur identifié par iacockpit.local-actor.id aux couples exacts employés par ProjectService et ActionService. Refuser tout autre acteur ou couple par défaut.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| src/main/java/org/jaalon/iacockpit/gateway/DenyAllAuthorizationService.java | Modifier | Décider selon les trois arguments. |
| src/test/java/org/jaalon/iacockpit/gateway/DefaultGatewayTest.java | Compléter | Couvrir la politique réelle et les refus via la passerelle. |
| ActionResourceTest.java et ProjectResourceTest.java | Vérifier et compléter si nécessaire | Prouver les effets du refus sur le rejeu avec la politique réelle dans un profil sans double de cette politique. |

### Signatures / Structures
Conserver `boolean isAuthorized(Actor actor, String resource, String operation)` et `SecurityGateway.enforce(String resource, String operation)`. Autoriser read, create et update sur project et action, link et unlink sur action uniquement.

### Tests à implémenter
Vérifier les huit couples acceptés, puis project/link, project/unlink, une ressource inconnue et une opération mal orthographiée. Refuser chaque couple pour un acteur étranger. Après une commande locale réussie, rejouer sa clé avec cet acteur et exiger 403 sans restitution du succès initial. Comparer les données, révisions et audits de succès avant et après chaque refus. Vérifier aussi le rejeu local autorisé sans double écriture.

### Critère de fin - tests verts (obligatoire)
Depuis la racine avec Java 21, Docker isolé et PostgreSQL jetable, exécuter en série `.\gradlew.bat test --tests '*GatewayTest' --tests '*ActionResourceTest' --tests '*ProjectResourceTest'` puis `.\gradlew.bat build --warning-mode all`. Coordonner les parcours isolés avec qa_execution.
Exiger les codes 0, Checkstyle et tests verts sans suppression, désactivation ni régression. Vérifier le profil IntelliJ Project Default sans exclusion et exiger zéro diagnostic ciblé. Renommer en `task-059-done.md` uniquement après validation complète et relecture indépendante.

### Documentation
Consigner les mesures avant et après dans le reçu et transmettre à story-docs en fin de story les opérations permises et les refus observés, sans conclure à un accès étranger antérieur. Contrat HTTP inchangé, aucun exemple .http requis.
