# Tâche #005 - Story #027 - Garder le focus visible après un refus et après la reprise

## Objectif
Permettre de corriger ou de réessayer au clavier dès le refus, puis retrouver la commande d'édition après une seule sauvegarde.

## Contexte
- Constats : B07
- P0 [B07](../validation/2026-12-25-1552-97325e7/B07.md), [observations](../cycles/004/focus.md) et [lot concurrent](../cycles/004/complement.md).
- Dépend de : Tâche #002
- Nécessaire pour : Tâche #004
- Responsable : fix_accessibilite
- Relecteur : qa_accessibilite
- [Story](../story.md), [conception](../conception.md), [qualité](../qualite.md), [seuils](../non-fonctionnel.md), C3 N3.

## Prompt
Après mandat distinct, respecter AGENTS.md et CONTRIBUTING.md. JDK 25 pour Gradle, compilation, tests et inspections. Code, commentaires, tests et commits en anglais. Aucun commit, déploiement ou envoi. Travailler en série, indépendamment de #006. Le coordinateur seul lance Docker et le navigateur.

Caractériser sur la version initiale puis rejouer à l'identique après correction. Distinguer la perte à la désactivation (BODY après 16/16 refus retardés et 1/24 immédiats) du retour manqué après succès (cas 548c30c8 à 320 px sous charge). Examiner le remontage après invalidation et le déplacement volontaire du focus. Corriger les mécanismes confirmés dans le composant existant sans attribuer leur introduction à #027. Si un mécanisme est infirmé, restituer la preuve sans changement spéculatif.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ProjectEditor.tsx | Modifier | Cycle de sauvegarde et retour du focus |
| web/tests/project-editor.test.tsx | Étendre | Régression Vitest sur refus, reprise et annulation |
| ci/runner/release.test.ts | Étendre | Contrôles Playwright du paquet exact, lignes 71 à 117 |
| ci/runner/browser.py, ci/test_runner.py | Modifier uniquement si de nouveaux titres sont indispensables | Synchroniser l'inventaire de confiance et ses tests |

### Signatures / Structures
Préserver ProjectEditor({ project, onDraftChange }: Props), close(success: boolean), save.isPending et les callbacks de useMutation. Conserver ApiV1ProjectsIdPatchRequest, ifMatch et idempotencyKey pour la même commande. Préserver la protection contre les envois multiples, les conflits 412 et les annonces. Aucun changement REST.

Les lignes 13 à 69 de ci/runner/browser.py verrouillent les 47 cas et les 14 contrôles axe. Insérer les nouveaux scénarios dans les tests existants sans modifier cet inventaire. Si de nouveaux titres sont indispensables, synchroniser explicitement SUITES, TITLES, AUDITS, EXPECTED et les tests associés sans affaiblir les garanties. Vérifier le refus des inventaires incomplets ou substitués et la réussite du rapport conforme avec `python -B -m unittest ci.test_runner` (code 0).

### Tests à implémenter
1. Sur projet A, description vide puis remplie, modifier, annuler, rouvrir au clavier puis au pointeur à 1280, 390, 320 et 640 × 400 px CSS. Isoler les vérifications de conflit et de liaison. Vérifier le retour à Edit Project après annulation.
2. Simuler un PATCH 503 immédiat puis retenu jusqu'à Saving project... et désactivation, reproduire aussi le délai de 300 ms. Dès l'alerte, avant Tab, clic ou saisie, observer document.activeElement, focusin et visibilité dans la fenêtre. Exiger Save Project actif et visible, brouillon intact et révision serveur inchangée. Si l'utilisateur s'est déplacé volontairement, ne pas reprendre le focus.
3. Réessayer au clavier puis par double clic au pointeur. Libérer le PATCH après les gestes, puis tester séparément la réponse rapide sans barrière. Un seul PATCH de reprise, relecture persistée à la révision initiale + 1, Project saved. puis focus visible sur Edit Project. Distinguer un focus absent d'un focus reçu puis perdu. Rejouer sous concurrence sur deux branches à 320 px. Aucun focus forcé par les tests, délai d'assertion allongé ou référence visuelle modifiée.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, installer le verrou avec npm.cmd --prefix web ci en copie isolée puis exécuter en série :

- `npm.cmd --prefix web test`
- `npm.cmd --prefix web run check`
- `npm.cmd --prefix web run lint`
- `python -B -m ci.qualify_probe $revision --copies 2`
- `python -B -m ci.qualify_probe $revision --concurrency`

Définir $revision au SHA complet vérifié de la copie jetable contenant le correctif. Python 3.13, Gradle 9.9.4, Playwright 1.66.1, axe 4.14.1 sur les octets Jenkins isolés, PostgreSQL et données synthétiques jetables. Deux copies froides en série, 4 CPU, 8 Gio et 10 Gio temporaires par runner, arrêt à saturation. Exiger codes 0, tous les parcours existants et nouveaux réussis, aucune violation nouvelle ni test neutralisé. Documenter les analyses axe incomplètes sans conclure sur le contraste. Réserver les attestations humaines à B03 après les automatismes.

### Documentation
Joindre par cas les versions, SHA, empreinte du paquet, traces expurgées, résultats avant et après, dispersion et nettoyage. Transmettre à story-docs le point de reprise et les limites des simulations. Seul le coordinateur renomme en task-005-done.md après tests verts et revue indépendante.
