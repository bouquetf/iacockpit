# Tâche #057 - Story #001 : Vérifier la résolution des variables du client HTTP

## Objectif
Déterminer combien des 264 avertissements sur 22 exemples dépendent du choix de l’environnement HTTP.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B19
- Fiche : [B19](../validation/2026-12-21-155854-a9341fc/B19.md) - P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Tâche #040
- Recontrôler a9341fc avec état local selon les [seuils du cycle 010](../cycles/010/qualite.md).

## Prompt
Sur copie indexée, mesurer sans environnement puis avec un environnement synthétique sélectionné dans le client HTTP. Inventorier par fichier et ligne les variables consommées, déclarées localement, fournies en entrée ou produites par une réponse. Ne lancer aucune requête. En cas de confirmation, limiter la préparation au contexte de test isolé et consigner la configuration reproductible.

Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger code, commentaires, exemples de code, tests et messages de commit en anglais. Conserver les explications fonctionnelles en français. Préserver les audits, les exemples terminés et les données utilisateur. Si le constat est infirmé, restituer les preuves sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| docs/stories/001/story/task-*-examples*.http | Lire | Comparer les 22 exemples, dont task-007-examples-done.http:5. |

### Signatures / Structures
Respecter la casse de `{{baseUrl}}`, `{{testBaseUrl}}`, des clés et des UUID. Sur copie uniquement, définir les entrées dans `http-client.env.json` avec une origine fictive réservée et des données synthétiques sans secret. Ne pas préremplir les sorties de `client.global.set`, notamment `project_id` de #002.

### Tests à implémenter
Comparer les diagnostics par variable à profil constant. Vérifier la disparition de chaque alerte imputable aux entrées renseignées. Retirer une entrée requise sur copie, vérifier son signalement puis sa disparition après restauration. Distinguer les sorties dépendantes d’une réponse des variables absentes. Signaler toute résolution invérifiable ou alerte persistante comme blocage.

### Critère de fin - tests verts (obligatoire)
Depuis la racine avec Java 21, exécuter `.\gradlew.bat build --warning-mode all` en série avec les autres builds. Exiger compilation, Checkstyle et tests verts. Avec le profil Project Default attesté par #040, plugin HTTP actif et indexation terminée, comparer `get_file_problems errorsOnly=false` et Inspect Code sur le périmètre initial et son delta. Archiver le XML complet, les versions, le périmètre et les compteurs avant et après, avertissements faibles compris. Exiger zéro diagnostic ciblé sans exclusion ni baisse de sévérité. Garder la tâche ouverte si la preuve est incomplète.

Exiger les codes 0 sans régression, suppression ni désactivation de tests. Renommer en `task-057-done.md` uniquement après validation et relecture indépendante.

### Documentation
Consigner la révision, les étapes, les résultats et les limites dans le reçu. Transmettre à story-docs en fin de story la portée du contrôle local, sans déduire le comportement du serveur. Aucun changement fonctionnel prévu.

Contrat inchangé. Aucun nouveau fichier .http requis.
