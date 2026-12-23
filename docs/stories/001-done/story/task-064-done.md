# Tâche #064 - Story #001 : Vérifier la création et l’édition avec une espace insécable comme seul nom de projet

## Objectif
Déterminer si un projet nommé uniquement U+00A0 peut être créé, identifié dans la liste et modifié sans être renommé. Corriger l’interface seulement si le défaut est reproduit et la règle métier établie.

## Contexte
- Story #001 : [Créer et retrouver projets et actions](../story.md), C1, avec préservation de C5 et C6
- Constats : M40
- Fiche : [M40](../validation/20261221-203008-a9341fc/M40.md) - P2 à confirmer
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune
- Référence a9341fc avec changements locaux et [seuils du cycle 015](../cycles/015/qualite.md). Préserver le travail de la tâche #063 sur la longueur Unicode. La définition d’un nom blanc constitue une question distincte.

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, exemples de code, commentaires, tests et messages de commit en anglais. Conserver les libellés existants et les explications fonctionnelles en français.

Commencer par caractériser les quatre saisies ci-dessous sur composants et dans Chromium isolé. Distinguer refus local, refus serveur, perte du nom accessible et blocage de l’édition. Si le risque est infirmé, restituer les preuves sans changement produit. Si le comportement attendu nécessite un arbitrage, présenter les observations et demander la règle avant toute modification de sémantique. Ne modifier ni serveur, ni contrat, ni client généré, ni données existantes, ni références visuelles.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ProjectList.tsx | Examiner puis modifier si justifié | Saisie, soumission et nom accessible du bouton de sélection. |
| web/src/components/ProjectEditor.tsx | Examiner puis modifier si justifié | Validité du nom, récupération d’un projet existant et sauvegarde. |
| web/tests/components.test.tsx | Compléter | Caractériser la création et la liste avec Testing Library. |
| web/tests/project-editor.test.tsx | Compléter | Vérifier le brouillon, les gardes et la requête. |
| web/tests/e2e/workflow.test.ts | Compléter | Suivre les échanges réels et la relecture après recharge. |

### Signatures / Structures
Dans `ProjectList({ onSelectProject, selectedProjectId })`, la garde teste la présence de `newProjectName` avant `projectApi.apiV1ProjectsPost({ idempotencyKey, projectCreateRequest: { name } })`. Le bouton affiche `project.name`. Dans `ProjectEditor({ project, onDraftChange }: Props)`, comparer `draft.name?.trim()` et la borne `Array.from(draft.name).length <= 255` aux annotations de `src/main/java/org/jaalon/iacockpit/project/ProjectCreateRequest.java` et `ProjectPatchRequest.java` (@NotBlank, javaWhitespace, schéma \S et CodePointLength). Mesurer l’acceptation effective. Préserver `projectApi.apiV1ProjectsIdPatch(request)`, le type `ApiV1ProjectsIdPatchRequest`, la clé d’idempotence et la révision initiale entre guillemets dans `ifMatch`.

### Tests à implémenter
1. Sur jeu jetable, écouter les mutations avant la saisie dans Project Name. Comparer `'\u00A0'`, `' '`, `'Alpha'` et `'Alpha\u00A0Beta'`. Soumettre avec Create Project et relever valeur brute, nombre de POST, corps, statut et résultat relu. Pour l’espace ASCII, vérifier le refus sans projet ajouté ni succès. Pour les deux noms usuels ou avec espace interne, exiger la conservation exacte et une création unique. Ne pas présumer du résultat U+00A0 seul.
2. Pour chaque création acceptée, retrouver le bouton dans Project list par sa position issue de la liste relue et vérifier l’UUID après sélection. Mesurer son nom accessible dans Chromium sans normaliser la valeur observée. Vérifier au clavier que le projet est identifiable et sélectionnable. Si le POST est refusé, relever l’erreur et tester séparément un ProjectDTO existant nommé U+00A0 en composant, en précisant la limite de cette simulation.
3. Via Edit Project, modifier uniquement Project description. Relever aria-invalid, alerte, état de Save Project et nombre de PATCH. Pour une sauvegarde permise, attendre un seul PATCH contenant uniquement la description, aucun Project saved. avant confirmation, puis une seule avancée de révision et les mêmes UUID et nom après recharge. En cas de blocage local, vérifier zéro PATCH même par Entrée. Préserver le brouillon en échec.
4. Si correction justifiée, appliquer la règle établie à la création et à l’édition, garantir un bouton au nom accessible distinctif et une voie de récupération explicite pour les projets existants. Ne jamais renommer silencieusement. Rejouer les cas et préserver les tests à 255 points de code acceptés et 256 refusés sans troncature.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec Node, npm et les dépendances verrouillées installées, lancer `npm.cmd --prefix web test -- tests/components.test.tsx tests/project-editor.test.tsx`. Avec qa_execution et Docker, utiliser la pile isolée via `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`. Conserver les traces Chromium avant et après toute correction. Respecter quinze minutes par mission.

Sur l’état final, exécuter en série `npm.cmd --prefix web run check`, `npm.cmd --prefix web run lint`, `npm.cmd --prefix web test`, `npm.cmd --prefix web run build` et la validation isolée ci-dessus. Exiger codes 0, suites existantes et ajouts verts sans omission, instabilité, suppression ni régression. Joindre l’export complet IntelliJ Project Default sur la révision évaluée, zéro erreur et zéro avertissement, faibles inclus, sans exclusion. Distinguer résultats ciblés et bilan global. Renommer en `task-064-done.md` uniquement après validation des critères, tests verts et relecture indépendante.

### Documentation
Consigner la matrice des quatre saisies, les preuves, les limites et tout arbitrage restant dans le reçu. À la livraison validée, transmettre à story-docs la règle confirmée et le parcours de récupération observable pour le guide 001 et le journal des changements. Aucun changement d’API ni exemple HTTP requis.
