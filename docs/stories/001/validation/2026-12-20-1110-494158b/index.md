# Story 001 — NO GO

Audit du 20 décembre 2026 à 11 h 10 sur master. Base HEAD 494158bbca867727b8e539cac36f518aaf73cdf3 comparée au travail local, fichiers non suivis inclus. [Story](../../story.md) · [Édition précédente](../2026-12-20-1054-494158b/index.md).

L’empreinte des changements locaux est restée identique pendant les contrôles. Avant publication, 31 ajouts indexés, 14 écarts locaux et 146 fichiers non suivis. L’index seul exclut notamment le frontend, les API projets/actions et la migration V1.2.0. Contrôler le contenu à livrer sans embarquer les réglages IDE. Aucun correctif, test ou changement de référence visuelle effectué.

## Priorités

Les douze constats antérieurs restent ouverts. M10 ajoute un écart d’audit vérifié sur PostgreSQL. Commencer par B01 et M01, puis respecter les dépendances. Les agents traitent une fiche à la fois sur demande explicite.

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B01](B01.md) | P0 | À corriger | fix_interface | Aucun | Isoler l’édition lors du changement de projet |
| [M01](M01.md) | P0 | À confirmer | fix_droits | Aucun | Contrôler les droits avant tout rejeu |
| [M10](M10.md) | P0 | À corriger | fix_backend | Aucun | Journaliser les valeurs pertinentes lors des modifications d’action |
| [B02 + M03](B02.md) | P0 | À corriger | fix_backend | [M01](M01.md) | Restituer le résultat initial des commandes rejouées |
| [B03](B03.md) | P0 | À corriger | fix_interface | [B01](B01.md) | Permettre la modification d’un projet |
| [M02](M02.md) | P1 | À corriger | fix_contrat | Aucun | Afficher les données confirmées après un conflit |
| [M04](M04.md) | P1 | À corriger | fix_accessibilite | Aucun | Restaurer le focus après ajout d’un lien |
| [M05](M05.md) | P1 | À corriger | fix_accessibilite | Aucun | Éviter le débordement avec texte agrandi |
| [M06](M06.md) | P2 | À confirmer | fix_backend | Aucun | Mesurer le coût de lecture des liens secondaires |
| [M07](M07.md) | P2 | À corriger | fix_contrat | Aucun | Vérifier le typage des réponses OpenAPI |
| [M08](M08.md) | P2 | À corriger | fix_interface | Aucun | Supprimer la requête de favicon en erreur |
| [M09](M09.md) | P1 | Contrôle bloqué | fix_outillage | Aucun | Rétablir le contrôle ESLint |


## Critères et observations

| Critère | Résultat et preuve |
|---|---|
| Créer, consulter, modifier | Bloqué. Édition du projet absente, écriture sur Alpha depuis Beta (B01, B03). |
| Identité et états | Même UUID et état OPEN après redémarrage. ActionStateTest et ActionResourceTest couvrent les transitions et la planification, sans preuve exhaustive des combinaisons. |
| Liens secondaires | Une seule relation en base, même action visible dans les deux contextes après recréation des conteneurs. |
| Droits, passerelle, audit | Échec M10. Les deux UPDATE ne contiennent que l’identifiant. M01 reste un risque statique, sans test de rejeu entre acteurs. |
| Rejeu et révision | PATCH initial 200, rejeux identique et divergent 500 au lieu de 200 et 409. Pas d’UPDATE supplémentaire. La révision périmée donne 412 sans écraser Remote. |
| Confirmation après enregistrement | Tests simulés réussis. En réel, le brouillon reste présent après le 412 mais la valeur distante manque dans l’alerte, tâche 004 non satisfaite. |

## Parcours Chromium

| Écran, état, saisie | Attendu et observé | Preuve |
|---|---|---|
| Liste vide simulée, 320, 390, 768 et 1440 px | Quatre comparaisons conformes. Trois scans axe sur liste et détail sans violation automatique, un contrôle incomplet sur le nom du conteneur. | [Rapport Playwright](../../../../../build/validation/iac-ui-85b46c0c1ff0/html/index.html) |
| 1280 × 800, pointeur, édition dans Alpha puis sélection de Beta, sauvegarde à 390 × 844 | Bloquant. Au lieu de sortir de l’édition, Beta présente encore Initial et le PATCH 200 modifie Alpha. Aucun contrôle pour renommer un projet. | [Capture](../../../../../build/validation/audit1110/project-switch.png) et [réponse](../../../../../build/validation/audit1110/ui.txt) |
| 390 × 844, saisie concurrente | Majeur. La réponse 412 est vide et My draft est conservé. Remote est bien en base mais absent de l’alerte. | [Conflit](../../../../../build/validation/audit1110/conflict.txt) |
| 320 × 800, Tab, Entrée et flèche, édition puis liaison | Moyen. Le lien est créé, le focus revient à BODY. Texte racine à 200 %, largeur 503 px au lieu de 320. Simulation CSS distincte du zoom navigateur. | [Clavier](../../../../../build/validation/audit1110/keys.txt) |
| 320 px après arrêt et recréation Compose avec conservation du volume, sélection au pointeur | Alpha et Beta restituent la même action sans débordement à taille normale. | [Persistance](../../../../../build/validation/audit1110/restart.txt) |

## Exécutions depuis la racine

| Commande | Code | Résultat |
|---|---|---|
| powershell.exe -NoProfile -File web/scripts/validate-ui.ps1 | 0 | 9 Chromium en 6,3 s. [Résultats et pièces jointes](../../../../../build/validation/iac-ui-85b46c0c1ff0/results.json). |
| npm.cmd --prefix web test | 0 | 4 Vitest |
| .\gradlew.bat test --tests '*ActionResourceTest' | 0 | 3 inclus dans les 17 |
| .\gradlew.bat build | 0 | [17 tests Java](../../../../../build/reports/tests/test/index.html), 10 XML récents. buildWeb et test exécutés, 14 tâches à jour. |
| npm.cmd --prefix web run check | 0 | TypeScript |
| npm.cmd --prefix web run lint | 1 | ESLint absent, contrôle bloqué |
| Docker Compose et Playwright CLI 0.1.27, run-code et lecture psql sur pile dédiée | 0 | Les commandes d’exploration ont abouti. [Erreurs applicatives](../../../../../build/validation/audit1110/replay-errors.txt) et [journal SQL](../../../../../build/validation/audit1110/audit.txt). Les deux piles ont été nettoyées. |

Les preuves sous build sont temporaires. Revoir au lecteur d’écran les annonces et la restitution du focus. Pas de certification WCAG, de mesure de charge, de migration sur une ancienne base peuplée ou de régénération du client. Surveiller les 500, les conflits 409/412, les incohérences d’audit et le coût SQL par lien. Certains rôles ont été repris par les mêmes agents, la passe performance a été effectuée localement.

## Reprise ciblée

```text
$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/2026-12-20-1110-494158b/B01.md
```
