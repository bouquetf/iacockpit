# 010 – Contraste de Save Project dès la réactivation

26 décembre 2026 à partir de 10 h 09. Branche story/027-evidence, base 97325e7bd8df14c89da8e64073d6458e58071605. [Défaut B09](../../validation/2026-12-26-0125-97325e7/B09.md), [sondes historiques](../010/contraste.md). Uniquement les changements de ce cycle. Les travaux précédents sur le focus restent intacts.

## Réalisation

a10 fix_accessibilite a d’abord étendu le test. e10 qa_execution a relu le protocole. Après reproduction, pre10 qa_accessibilite a vérifié la preuve initiale. La différence de cadence, dix relevés au lieu de douze sous le seuil, ne remet pas en cause les trois échecs dès le premier relevé. a10 a ajouté la classe save-project uniquement au bouton et retiré la transition de fond pour cette classe. Aucune modification du comportement de soumission, de l’API, des références visuelles ou des autres boutons. À transmettre au guide fonctionnel lors de la livraison, le bouton redevient lisible immédiatement après un refus.

| Fichier | SHA-256 initial abrégé | SHA-256 corrigé abrégé |
|---|---|---|
| web/tests/e2e/project-errors.test.ts | 93b688967735df33 | 1c56aa11355eb2cd |
| web/src/components/ProjectEditor.tsx | b79161d7a7d5e1ff | c14d738f5c27f132 |
| web/src/index.css | 1092be7bebc13188 | 5418fd68075965f8 |

## Essais du coordinateur

Copie privée des 1 828 fichiers Git suivis et non ignorés, y compris les ajouts locaux. Octets comparés à la copie, puis synchronisation vérifiée du test et des deux sources par phase. Docker 29.9.2, Compose 5.6.1, projet éphémère unique par passage, aucun port publié, PostgreSQL 17 temporaire, Java 25, Gradle 9.9.4. Avertissement de chargement natif Gradle. La commande de validation reconstruit avec une alternative CDI de test. Aucune base de développement. Aucune mise à jour des références.

Node 22.20.0 et npm 10.9.3. Depuis la racine isolée, commandes en série après correction, codes 0.

- `npm.cmd --prefix web ci --offline --no-audit --no-fund`, 452 paquets, 12,626 s.
- `npm.cmd --prefix web run check`, 2,846 s. `npm.cmd --prefix web run lint`, 4,058 s.
- `npm.cmd --prefix web test`, 80 tests dans neuf fichiers en 6,32 s, dont succès et déplacement volontaire du focus. Commande en 7,230 s.
- `npm.cmd --prefix web run build`, 3,923 s.
- `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`, même commande avant correction, après et sur témoin dégradé. Durées ci-dessous pour Playwright seul, hors construction et démarrage. Un worker Chromium Playwright 1.66.1, aucune reprise ni aucun saut.

## Résultats

[Mesures expurgées](mesures.json), neuf trames consécutives par scénario. Le premier PATCH est retenu jusqu’à la fin des animations de désactivation. La collecte démarre avant libération, sans attendre le retour du focus ou la stabilisation. Ratios calculés à partir des deux couleurs sRGB sans arrondi avant comparaison, seuil 4,5 pour 1. Ordre des cas à 320 × 800 au clavier, premier 503, puis 412 avec GET 200 et 412 avec GET 503. Le test vérifie aussi le brouillon, la révision 7, le verrouillage, l’alerte, le focus visible, le nombre de PATCH, le débordement, l’annulation et la réouverture.

| Pile | Code | Playwright | Durée | Trames sous seuil par cas |
|---|---|---|---|---|
| iac-ui-b28bfdb3bc48, initial | 1 attendu | 41 réussis, 3 échecs de contraste | 41,071 s | 4, 3, 3 |
| iac-ui-eedf219fdf18, corrigé | 0 | 44 réussis | 42,936 s | 0, 0, 0 |
| iac-ui-a776b7b5481e, témoin avec le TSX corrigé et le CSS initial | 1 attendu | 41 réussis, 3 échecs de contraste | 43,169 s | 4, 4, 4 |

Minimum initial et témoin 1,708118 pour 1. Après correction les 27 rapports atteignent 5,001743 pour 1, dès la première trame active et focalisée. Les 81 observations sont actives et focalisées. Les deux séries en échec ne présentent que Low-contrast active frames pour les trois cas ciblés. CSS corrigé rétabli dans la copie privée. Aucun témoin livré.

Présence des trois rapports HTML vérifiée et résultats JSON analysés. Chaque relevé contient 44 traces ZIP identifiées et six pièces axe-core 4.14.1 sans violation ni résultat incomplet dans les états analysés. Les champs digest de mesures.json lient les relevés privés 011-*-proof.json, contenant les empreintes des traces. Les pièces brutes restent temporaires hors dépôt. Les quatre types de ressources Docker dédiées, conteneurs, réseaux, images et volumes, ont été contrôlés absents après chaque exécution.

## Limites

Les six audits axe ne portent pas directement sur les trois reprises. Les mesures de couleurs calculées ne prouvent pas la cadence physique. Les résultats indéterminés historiques du champ description restent à examiner. Aucun changement de ci/runner/browser.config.cjs, dont la sélection exclut ce fichier E2E. Un passage complémentaire sur le paquet exact reste nécessaire en B03. Aucune qualification des rapports D01, validation manuelle ou décision de promotion.

Vérifications `git diff --check` et `python -B tools/workflow.py` réussies. Notifications de conversion LF vers CRLF préexistantes sur ci/evidence.py et ci/test_build.py. Comparaison séparée des modifications avec les octets du cycle 010, y compris le test non suivi. Code et commentaires en anglais.

## Relecture et clôture

i10 qa_increment et r10 qa_accessibilite favorables le 26 décembre vers 10 h 26. Recalcul indépendant des 81 ratios et rapprochement avec les pièces jointes. Aucun écart bloquant ni reprise. [Tâche 010 terminée](../../story/task-010-done.md).
