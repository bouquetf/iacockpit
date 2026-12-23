# Tâche #056 - Story #001 : Isoler les projets des deux scénarios de rejeu

## Objectif
Rétablir la preuve de C5 et C6 après perte du premier 201 de création d’action, tout en conservant la preuve du 204 de liaison.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : M34
- Fiche : [M34](../validation/2026-12-21-155854-a9341fc/M34.md) - P1
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune
- Recontrôler a9341fc avec état local selon les [seuils du cycle 010](../cycles/010/qualite.md).

## Prompt
Examiner results.json du passage iac-ui-282ca518eee5 et la trace 6068f. Reproduire sur la pile jetable complète. La liaison de #053 puis le POST de #028 créent chacun un projet Replay source. Deux boutons correspondent avant toute soumission. Donner un nom anglais distinct à chaque source, conserver les autres données et le même ordre de suite. Aucun changement produit, nettoyage de base partagée ni mise à jour des références visuelles.

Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger code, commentaires, exemples de code, tests et messages de commit en anglais. Conserver les explications fonctionnelles en français. Préserver les audits, les exemples terminés et les données utilisateur. Si le constat est infirmé, restituer les preuves sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/tests/e2e/ui.test.ts:469-524,781 et suivantes | Modifier | Isoler les données et vérifier la sélection avant et après recharge. |

### Signatures / Structures
Conserver `create(page: Page, path: string, data: object)` et les deux variantes de POST. Dans `selectProject`, utiliser `page.getByRole('button', { name: project.name, exact: true })` comme dans le scénario de liaison. Vérifier une seule correspondance avant le clic. Éviter `first()` et `nth()` aussi pour le résultat créé.

### Tests à implémenter
- Garder les deux scénarios dans la même suite. Sur copie, réintroduire les noms identiques et constater l’échec strict, puis vérifier la réussite avec les noms distincts.
- Après le premier 201 réel intercepté et perdu, exiger une alerte, la saisie intacte et aucun résultat visible. Après reprise, vérifier exactement deux 201, même clé non vide et même UUID, champ vidé et un seul résultat après recharge et resélection. Couvrir aussi la création de projet.
- À 320 × 800 au clavier, conserver deux 204 avec clé, révision et cible identiques, absence de confirmation avant réception, focus restauré puis une liaison et une seule progression de révision. Reprendre la vérification d’une seule entrée d’audit sur base jetable décrite dans [le reçu 053](../cycles/010/task-053.md).

### Critère de fin - tests verts (obligatoire)
Depuis la racine avec Node, dépendances web installées, Java 21 et Docker disponibles, exécuter en série sur la pile isolée avec PostgreSQL jetable.

1. `npm.cmd --prefix web run check`
2. `npm.cmd --prefix web run lint`
3. `npm.cmd --prefix web test`
4. `npm.cmd --prefix web run build`
5. `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`

Exiger zéro avertissement ESLint et les 30 cas Chromium réussis sans omission ni instabilité. Archiver results.json, rapport HTML et traces. Contrôler les diagnostics IDE sur le fichier final et signaler toute limite de couverture.

Exiger les codes 0 sans régression, suppression ni désactivation de tests. Renommer en `task-056-done.md` uniquement après validation et relecture indépendante.

### Documentation
Consigner la révision, les étapes, les résultats et les limites dans le reçu. Transmettre à story-docs en fin de story les garanties observées après perte de réponse et les limites de la simulation. Aucun changement fonctionnel prévu.

Contrat inchangé. Aucun nouveau fichier .http requis.
