# Tâche #062 - Story #001 : Garantir le contraste des boutons ghost au survol

## Objectif
Mesurer le contraste réel de Edit Project actif et garantir au moins 4,5:1 au repos et au survol.

## Contexte
- Story #001 : [Projets et actions](../story.md) C1 et C3
- Constats : M38
- Fiche : [M38](../validation/20261221-181129-a9341fc/M38.md) - P2
- Responsable : fix_accessibilite
- Relecteur : qa_accessibilite
- Dépend de : Aucune
- Référence a9341fc avec travail local et [seuils du cycle 012](../cycles/012/qualite.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger code, commentaires, exemples de code, tests et messages de commit en anglais. Conserver les explications fonctionnelles en français, les libellés existants et les historiques.

Sur Chromium isolé avec projet synthétique, mesurer avant toute modification du style. Si le rendu infirme le défaut, restituer les preuves sans changement produit. Sinon ajuster uniquement la paire de couleurs du survol concerné, en conservant focus visible, dimensions et références visuelles.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/index.css | Ajuster si confirmé | Cibler `button.ghost:hover`. |
| web/src/components/ProjectEditor.tsx, web/src/components/ProjectDetail.tsx et web/src/components/ActionForm.tsx | Lire | Identifier les usages partagés. |
| web/tests/e2e/ui.test.ts | Compléter | Vérifier le rendu actif et le parcours clavier. |

### Signatures / Structures
Cibler `page.getByRole('button', { name: 'Edit Project', exact: true })`. Vérifier que le bouton est actif. Lire `getComputedStyle` au repos puis après `hover()` et stabilisation de la transition de 70 ms. Tenir compte du fond effectif des ancêtres en cas de transparence.

### Tests à implémenter
Calculer les luminances relatives sRGB linéarisées et comparer le rapport non arrondi à 4,5 (WCAG 2.2, 1.4.3 AA). Prouver que le contrôle rejette #0f62fe sur #e5edff (environ 4,26) et accepte le texte initial sur blanc (environ 5,00). Joindre couleurs, rapports et captures avant et après. Vérifier aussi à 320 px sans troncature ni débordement. Au clavier seul, tabuler jusqu’à Edit Project, vérifier le focus visible, ouvrir par Entrée, constater le focus sur `#edit-name` puis atteindre Cancel Project Edit et confirmer le retour du focus au déclencheur après annulation.

### Critère de fin - tests verts (obligatoire)
Depuis la racine avec Node, npm et dépendances verrouillées installées, exécuter en série `npm.cmd --prefix web run check`, `npm.cmd --prefix web run lint` et `npm.cmd --prefix web test`. Avec qa_execution et Docker, coordonner `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` sur la pile isolée sans publication. Exiger les codes 0, zéro avertissement ESLint et zéro diagnostic ciblé IntelliJ Project Default sans exclusion. Conserver les 30 scénarios Chromium et les nouveaux contrôles verts sans omission, instabilité, suppression ni régression. Renommer en `task-062-done.md` uniquement après validation complète et relecture indépendante.

### Documentation
Consigner les mesures et limites Chromium dans le reçu. Transmettre à story-docs en fin de story la lisibilité vérifiée et le parcours clavier, sans conclure à une certification globale. Contrat HTTP inchangé, aucun exemple requis.
