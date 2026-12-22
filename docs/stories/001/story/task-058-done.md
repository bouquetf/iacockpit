# Tâche #058 - Story #001 : Vérifier la transmission des ETag aux préconditions HTTP

## Objectif
Confirmer ou infirmer les trois avertissements faibles sur la lecture de la révision du projet et vérifier la valeur finale de If-Match.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B20
- Fiche : [B20](../validation/2026-12-21-155854-a9341fc/B20.md) - P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Tâche #040
- Recontrôler a9341fc avec état local selon les [seuils du cycle 010](../cycles/010/qualite.md).

## Prompt
Sur copie isolée, inspecter les types chargés du plugin HTTP et caractériser `response.headers.getState("ETag")`. Comparer au mécanisme déclaré par cette version du plugin sur réponse synthétique. Tester dans un script de référence jetable sans contacter le localhost utilisateur. Si nécessaire, proposer un exemple séparé dans le reçu. Conserver intégralement la source historique.

Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger code, commentaires, exemples de code, tests et messages de commit en anglais. Conserver les explications fonctionnelles en français. Préserver les audits, les exemples terminés et les données utilisateur. Si le constat est infirmé, restituer les preuves sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| docs/stories/001/story/task-002-examples-done.http:13,14,35 | Lire | Suivre les révisions du POST et du PATCH vers les deux préconditions. |

### Signatures / Structures
Suivre `client.global.set`, `project_revision` et `stale_project_revision`. Contrôler le rendu de `If-Match: "{{project_revision}}"` et `If-Match: {{stale_project_revision}}`. Vérifier les deux guillemets, y compris après le remplacement partiel effectué par le script historique.

### Tests à implémenter
Simuler les ETag `"12"` puis `"13"`. Exiger `"12"` au premier PATCH, `"13"` comme valeur courante ensuite et `"12"` conservé pour le conflit 412, sans guillemet surnuméraire. En absence d’ETag, exiger un échec explicite avant réutilisation d’une valeur en mémoire. Sur copie, injecter une méthode inconnue et vérifier son signalement puis sa disparition après retrait. Exiger zéro diagnostic sur la lecture de référence. Si l’historique reste signalé, maintenir le blocage.

### Critère de fin - tests verts (obligatoire)
Depuis la racine avec Java 21, exécuter `.\gradlew.bat build --warning-mode all` en série avec les autres builds. Exiger compilation, Checkstyle et tests verts. Avec le profil Project Default attesté par #040, plugin HTTP actif et indexation terminée, comparer `get_file_problems errorsOnly=false` et Inspect Code sur le périmètre initial et son delta. Archiver le XML complet, les versions, le périmètre et les compteurs avant et après, avertissements faibles compris. Exiger zéro diagnostic ciblé sans exclusion ni baisse de sévérité. Garder la tâche ouverte si la preuve est incomplète.

Exiger les codes 0 sans régression, suppression ni désactivation de tests. Renommer en `task-058-done.md` uniquement après validation et relecture indépendante.

### Documentation
Consigner la révision, les étapes, les résultats et les limites dans le reçu. Transmettre à story-docs en fin de story la portée du contrôle local, sans déduire le comportement du serveur. Aucun changement fonctionnel prévu.

Contrat inchangé. Aucun nouveau fichier .http requis.
