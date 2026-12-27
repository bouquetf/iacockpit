# Tâche #010 — Story #027 — Garder Save Project lisible dès sa réactivation

## Objectif
Garantir un contraste du texte d’au moins 4,5:1 dès la première trame active après un refus, y compris au retour du focus.

## Contexte
- [Story #027](../story.md), [conception](../conception.md), [qualité](../qualite.md), [protocole](../non-fonctionnel.md), C3 et N3
- Constats : B09
- [B09](../validation/2026-12-26-0125-97325e7/B09.md) P2, [audit 010](../validation/2026-12-26-0125-97325e7/index.md), base 97325e7 et état local
- Dépend de : Tâche #005, Tâche #009
- Nécessaire pour : Tâche #004 avant gel, puis Tâche #003 sur le paquet exact
- Responsable : fix_accessibilite
- Relecteur : qa_accessibilite

## Prompt
Sous mandat de correction distinct, respecter AGENTS.md et CONTRIBUTING.md. Utiliser JDK 25 pour Gradle, compilation, tests et inspections. Écrire code, commentaires, tests et messages de commit en anglais. Aucun commit ni publication. Conserver les changements locaux. Le coordinateur habilité seul lance Docker et le navigateur sur copie isolée avec données synthétiques.

Partir des [trois parcours de #009](../cycles/010/task-009.md) et des [mesures](../cycles/010/contraste.md). La transition commune de 70 ms existait avant cette story. Douze relevés sur 27 sont sous le seuil, avec un minimum de 1,71:1 et une valeur stabilisée de 5:1. Ne pas rouvrir B07. Reproduire avant de corriger. Si les résultats divergent, documenter les conditions et soumettre les preuves au relecteur avant toute modification produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/tests/e2e/project-errors.test.ts | Étendre | Mesurer le contraste pendant les trois reprises au clavier |
| web/src/components/ProjectEditor.tsx:63–73,116 | Modifier | Donner au seul bouton Save Project une classe explicite |
| web/src/index.css:33–62 | Modifier | Supprimer pour cette classe l’interpolation du fond problématique |

### Signatures / Structures
Préserver la référence submit, la soumission implicite, le verrouillage par save.isPending ou validité, le focus et les styles des autres commandes. Le sélecteur par attribut type=submit ne cible pas ce bouton. Conserver checkLayout(page: Page, form: Locator), le Locator save et la libération release() dans finally. Collecter par trame le temps relatif, l’état actif, le focus, les couleurs calculées et le rapport de contraste. Aucun changement de contrat HTTP, de profil de qualification ou de référence visuelle.

### Tests à implémenter
1. À 320 × 800 dans Chromium, sur trois chargements neufs d’Atlas, déclencher par Entrée le premier PATCH retenu. Couvrir 503, puis 412 avec GET 200 et 412 avec GET 503. Conserver les contrôles de verrouillage et du brouillon. Attendre la fin des transitions de désactivation avant de libérer la réponse.
2. Armer requestAnimationFrame dans la page avant release() sans bloquer la libération. Ignorer uniquement les trames désactivées. Relever les neuf premières trames actives consécutives sans attendre l’alerte, le focus ou la stabilisation pour commencer. Borner la collecte et refuser les mesures manquantes. Linéariser les composantes sRGB du texte et du fond, pondérer par 0,2126, 0,7152 et 0,0722. Vérifier pour chaque trame le rapport (luminance claire + 0,05) / (luminance sombre + 0,05) sans arrondi avant comparaison.
3. Exiger trois échecs de contraste avant correction, puis 27 mesures sur 27 au moins égales à 4,5:1 après correction. Sur copie éphémère, rétablir la transition dégradée pour vérifier la détection. Écarter cette variante du livrable.
4. Vérifier séparément le retour du focus visible sans le forcer, l’alerte attendue, les valeurs saisies, la révision 7 dans If-Match, un seul PATCH, aucun débordement, puis Tab, annulation et réouverture sur les valeurs attendues. Conserver les contrôles du déplacement volontaire du focus et du retour sur Edit Project après succès.

### Critère de fin - tests verts (obligatoire)
Depuis la racine de la copie isolée, Node 22 et npm 10 avec le verrou web, lancer en série les commandes suivantes. Le coordinateur habilité utilise la dernière commande pour les observations avant et après correction et la contre-épreuve.

1. `npm.cmd --prefix web ci --offline --no-audit --no-fund` avec cache complet
2. `npm.cmd --prefix web run check`
3. `npm.cmd --prefix web run lint`
4. `npm.cmd --prefix web test`
5. `npm.cmd --prefix web run build`
6. `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`

Après correction, exiger tous les codes à 0, les trois cas identifiés et réussis, tous les parcours existants verts sous Playwright 1.66.1, aucune nouvelle violation axe 4.14.1, aucun test neutralisé et nettoyage réussi. Conserver les traces expurgées même en échec. Sans preuve, garder la tâche ouverte. Seul le coordinateur renomme en task-010-done.md après tests verts et revue indépendante.

### Documentation
Transmettre à story-docs le résultat observable à la réactivation et les limites. Fournir versions, commandes, durées, mesures avant et après, témoin dégradé et rapports expurgés. Les couleurs calculées ne prouvent pas la cadence physique. Ne pas reclasser les observations axe du champ description. La pile locale reconstruit le livrable et ci/runner/browser.config.cjs exclut ce fichier de test. Maintenir la vérification complémentaire B03 sur paquet exact après D01.
