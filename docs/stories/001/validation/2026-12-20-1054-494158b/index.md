# Story 001 — NO GO

Audit du 20 décembre 2026 à 10 h 54, reconstitué à partir du [rapport local](../../../../../build/validation/story-001-f81c2.md). Branche master, HEAD 494158b et travail local incluant les fichiers non suivis. Les preuves de build sont temporaires. Relire la [story](../../story.md) et vérifier le code courant avant toute intervention.

## Travaux ouverts

Les fiches décrivent l’état au moment de l’audit. M03 et B02 partagent la même correction. Commencer par les P0 et respecter les prérequis. Pour éviter les conflits, un seul agent écrit à la fois.

| Fiche | Priorité | État initial | Responsable | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P0 | À corriger | fix_interface | Aucun | Isoler l’édition lors du changement de projet |
| [M01](M01.md) | P0 | À confirmer | fix_droits | Aucun | Contrôler les droits avant tout rejeu |
| [B02 + M03](B02.md) | P0 | À corriger | fix_backend | [M01](M01.md) | Restituer le résultat initial des commandes rejouées |
| [B03](B03.md) | P0 | À corriger | fix_interface | [B01](B01.md) | Permettre la modification d’un projet |
| [M02](M02.md) | P1 | À corriger | fix_contrat | Aucun | Afficher les données confirmées après un conflit |
| [M04](M04.md) | P1 | À corriger | fix_accessibilite | Aucun | Restaurer le focus après ajout d’un lien |
| [M05](M05.md) | P1 | À corriger | fix_accessibilite | Aucun | Éviter le débordement avec texte agrandi |
| [M06](M06.md) | P2 | À confirmer | fix_backend | Aucun | Mesurer le coût de lecture des liens secondaires |
| [M07](M07.md) | P2 | À confirmer | fix_contrat | Aucun | Vérifier le typage des réponses OpenAPI |
| [M08](M08.md) | P2 | À corriger | fix_interface | Aucun | Supprimer la requête de favicon en erreur |
| [M09](M09.md) | P1 | Contrôle bloqué | fix_outillage | Aucun | Rétablir le contrôle ESLint |

## Reprise ciblée

```text
$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/2026-12-20-1054-494158b/B01.md
```

## Critères et preuves

| Critère | Résultat |
|---|---|
| Création, consultation et édition | B01, B03 bloquent la modification fiable |
| Identifiants et états | Même UUID après redémarrage, indépendance des échéances à approfondir |
| Lien secondaire | Même action dans Alpha et Beta après redémarrage |
| Passerelle et audit | M01 à confirmer par tests de refus et contrôle de l’audit |
| Idempotence et révision | B02 et M03, deux erreurs HTTP 500, refus 412 effectif |
| Confirmation après enregistrement | M02, brouillon conservé mais valeurs confirmées absentes de l’alerte |

## Contrôles sur cette édition

Depuis la racine, `.\gradlew.bat build` (17 tests), `npm.cmd --prefix web test` (4), `npm.cmd --prefix web run check` et `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` (9 Chromium) ont réussi avec code 0. Le lint a échoué avant analyse, code 1.

[Rapport Playwright](../../../../../build/validation/iac-ui-56810d1a19c5/html/index.html) · [Redémarrage et UUID](../../../../../build/validation/review-restart.txt). Quatre captures de liste vide simulée de 320 à 1440 px, parcours réels au clavier et au pointeur sur PostgreSQL isolé. Trois analyses axe sans violation automatique. Vérification du nom accessible et du lecteur d’écran à poursuivre dans M04. Aucun verdict global WCAG.

Avant livraison, contrôler les 127 fichiers non suivis au moment de l’audit, dont les API et l’interface absentes de l’index. Ne rien indexer automatiquement. La migration depuis une version antérieure peuplée reste à vérifier. Surveiller erreurs 500, conflits 409/412 et doublons d’audit.
