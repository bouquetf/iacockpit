# Contraste à 320 pixels – mesures complémentaires du coordinateur

26 décembre 2026 de 01 h 12 à 01 h 16, même copie privée dist et intervention Playwright que le [reçu 009](task-009.md). Variantes de la sonde en dehors du dépôt, API simulée. Chromium sans interface, un worker, zéro reprise. Mesures exploratoires, aucun changement des sources ni du navigateur de qualification. Les codes 0 concernent le parcours et la collecte. Ils ne valident pas le contraste.

## Save Project à la réactivation

Rejouer les trois scénarios et attendre la fin des animations du bouton désactivé avant de libérer la réponse retenue. Lancer requestAnimationFrame juste avant cette libération, ignorer les trames désactivées et relever neuf fois le temps, le focus actif, la couleur du texte et celle du fond calculées. Convertir chaque composante sRGB en luminance linéaire et appliquer les poids 0,2126, 0,7152 et 0,0722. Avec texte blanc, ratio 1,05 divisé par la luminance du fond augmentée de 0,05.

| Cas | Trames actives et focalisées avec texte blanc | Ratios successifs |
|---|---|---|
| Premier 503 | 9/9 | 1,71 · 1,71 · 2,75 · 3,81 · 4,55 · 4,97 · 5 · 5 · 5 |
| 412 puis GET 200 | 9/9 | 1,71 · 1,71 · 2,75 · 3,80 · 4,55 · 4,97 · 5 · 5 · 5 |
| 412 puis GET 503 | 9/9 | 1,71 · 1,71 · 2,75 · 3,80 · 4,55 · 4,97 · 5 · 5 · 5 |

Première mesure à +0 ms, quatrième à +50 ms, cinquième à +66 ms. Les trames calculées ne garantissent pas la fréquence d’affichage de chaque écran. Le signal est cohérent avec la transition de 70 ms de web/src/index.css, du gris #c6c6c6 au bleu #0f62fe. Le contrôle axe après stabilisation ne détecte pas ce passage.

Contre-épreuve dans la page éphémère avec page.addStyleTag. Cibler button[type=submit] dans le formulaire ne change rien, le type est implicite. Avec `form[aria-label="Edit project"] button:not([type]) { transition-property: none }`, 5,00 dès la première mesure et sur les 27 observations. Cette règle expérimentale dépend du balisage. Préférer une cible explicite et un test permanent pour la correction. La feuille de style commune préexistait à cette tâche. Aucun constat de nouvelle régression du CSS par les tests.

## Description après alerte

Sur les trois alertes, texte noir sur fond blanc opaque. Pour chaque cas, les 9 044 coordonnées entières intérieures testées via document.elementFromPoint renvoient le champ. La sonde ajoute en mémoire une sortie de diagnostic au point elmPartiallyObscured de axe-core 4.14.1 sans changer sa décision. Le rectangle texte utilisé par axe est identique au rectangle externe du textarea, 240 × 40 pixels CSS. Le client et la zone de défilement mesurent 238 × 38. Avec overflow auto et padding vertical nul, fullyEncompasses dans axe.js lignes 29623 à 29628 borne le bas à 38 pixels du haut. Les bordures expliquent cet écart de deux pixels. Aucun masquage par une autre cible détecté par ce sondage. Ce contrôle ne prouve pas la lisibilité de chaque pixel et ne requalifie ni les observations historiques ni le paquet.

## Traces privées

Fichiers temporaires ui010, scripts Python lançant la même commande Playwright que 009 avec configurations et sorties distinctes. Trois parcours réussis par ligne, codes 0. Empreintes SHA-256 des journaux.

| Script et journal | Durée | SHA-256 |
|---|---|---|
| confirm | 5,5 s | 2b507cacb8753f0bb65cd5c8e644daa920bbe3728c418df169939aef47a45832 |
| geom | 4,0 s | 5d63254bdf81666674f9aa38efda44128db26bed30d79211714ec12becafbbd3 |
| frames | 3,1 s | 7f89eca8a11fb9c145312b87ea4666563dd581c6e8a43d83ed056d9db8497a82 |
| control | 3,2 s | cd27061e4dd1d688141406d34f766e650ac3b89256b77cbd62c0ea1e7781c01d |
| implicit | 3,1 s | de780600a7e702e3a404ea925a591e9e4e75971a509fd2d35796d730c30e5dc2 |
