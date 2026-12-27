# Essais Jenkins sur branches synthétiques

25 décembre, 13h56–14h27. Coordinateur seul, SHA applicatif 97325e7bd8df14c89da8e64073d6458e58071605, job main pipeline 027. Runner `sha256:d8a2fb2886d44af48daeef20f29233fdc7f37db98d4bc71b7d41f91bc44a01a4`, navigateur `sha256:7a30fd4b12e9f2fd789cf9e5b4e18f2943cec1eeef0ac662f4348c8979e2523c`. Quatre builds successifs, Jenkins et PostgreSQL jetables, aucun déploiement.

1. Altérer le texte de l’erreur 503 de ProjectEditor.tsx uniquement sur la branche synthétique. Le paquet source passe. Huit cas release échouent sur la combinaison à la ligne 73, conservation des 47 traces expurgées et retrait du paquet combiné. La CLI renvoie FAIL (1).
2. Restaurer les octets d’origine par un nouveau commit fictif. Vérifier l’égalité des arbres, les huit identifiants désormais réussis, la consultation de l’échec puis du succès à 80 et 120 colonnes après nettoyage des runners. Recueillir le canevas avec ci.evidence --requirements. Déplacer puis restaurer chaque pointe séparément avec git update-ref sur le seul dépôt jetable. Vérifier que promotion.inputs refuse chaque déplacement et reconnaît à nouveau le contexte après restauration.
3. Rejouer ces contrôles de pointes sur deux autres combinaisons. Les trois succès Jenkins ont chacun 47 cas et 14 contrôles axe sans violation, analyse incomplète ni trace manquante. Sans revue, ci.evidence --promotion renvoie BLOCKED (2).

## Extraits

Ligne RESULT par témoin, tentative, build, état Jenkins, SHA testé, SHA-256 du manifeste, code et décision. La seconde occurrence de fault relit la même tentative.

```text
Batch complete: 1 attempts in 348.0s
UI fcad145555221090f5bcf2f5b4dde3de2857db4c3311a142ffcca76fdd815bab 75625 ms 1 47 cases 6 axe checks 0 incomplete 0 violations 0 missing traces
RESULT fault 2c78f31b1dcf4aa5b9e6132d0f3b908c 1 FAILURE c7a06ea7e848bf09dc88c68e9299f5f5a0960e05 64219b83250a6894ca19f699756ab68af78283c6c3625d191777f86a65a6b3be 1 Promotion FAIL
Batch complete: 1 attempts in 307.5s
UI d30f92fefc5dab2d721f2449a2e4e426debc4ecfc8fcb80b7fce50031f7dbd3c 44764 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
RESULT weak 135c8f8b67d244329161de45a13ab7d9 2 SUCCESS 1dae05afd9beeff2078057a30348e3891aae6613 aed68e9a4da7ca6fb272dce0e842a6da150a8f8154b37c8d063b6ce3797e0b86 2 Promotion BLOCKED
TIPS rejected separately then restored weak
UI fcad145555221090f5bcf2f5b4dde3de2857db4c3311a142ffcca76fdd815bab 75625 ms 1 47 cases 6 axe checks 0 incomplete 0 violations 0 missing traces
RESULT fault 2c78f31b1dcf4aa5b9e6132d0f3b908c 1 FAILURE c7a06ea7e848bf09dc88c68e9299f5f5a0960e05 64219b83250a6894ca19f699756ab68af78283c6c3625d191777f86a65a6b3be 1 Promotion FAIL
RECOVERY 8
Batch complete: 1 attempts in 309.2s
UI ce54acc2835fa268b5909b07f7ca5dc7db6ab5d5c74ace8bf521a74c6bed4f9c 44508 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
RESULT move 2518d760df974a259b7967f12c5d0497 3 SUCCESS 0e4b0d71651fec931274ff50ffb0405a22a7c0ec b66f940bffd16a98c76b1cfa8b21ae603e819afdb6f7145237cc6ecec8268244 2 Promotion BLOCKED
TIPS rejected separately then restored move
Batch complete: 1 attempts in 305.2s
UI 6de22a0984a4083a82b6e58850f13a2ce3317e49bd0580999fb0df49a17b8f38 44815 ms 0 47 cases 14 axe checks 0 incomplete 0 violations 0 missing traces
RESULT worse 09a4f70990c741f1b52fe81468435d3d 4 SUCCESS 727c84b091f9819203135da49c516d4b5db66b7f c7a0fef62389dea63574d1e636c95b6f131876f2691bdf092b635f6032747d8b 2 Promotion BLOCKED
TIPS rejected separately then restored worse
```

Parents cible et source puis empreintes des inventaires combinaison et cible. Lignes ref et can, préfixes des condensats des cinq rapports locaux de [004](task-004.md) par ordre du tableau. Dernière ligne, exemple de cas, taille de trace en échec, empreintes avant et après rétablissement.

```text
weak ['879e5b37483adb1427227613338e9a959b5b8705', '4ce0c2e3616d1184300d8817aba3393d94b2c090'] b886ac1042932d83492b2a2f8bca5dc4a629acc4056f7905b39e17326272f4a6 2f1bc894d421824b239143ba7e1ef526ec46b45b86f490a51e5450f719cd2c25
move ['879e5b37483adb1427227613338e9a959b5b8705', 'b6119b6417388ba1591e9eba3fccc9c07bb946a6'] a0954165668409d9a0d1ef08ef2efe68a8cc123a8fc549ae14e1011b16fd016b 2f1bc894d421824b239143ba7e1ef526ec46b45b86f490a51e5450f719cd2c25
worse ['879e5b37483adb1427227613338e9a959b5b8705', '9dad4b2f6fece9dfb22caf1ce01329227b69daf7'] 18c65f1ebb541da98d9be743786556c15d4aa4f28c1902a1208bc2b1c4df67a6 2f1bc894d421824b239143ba7e1ef526ec46b45b86f490a51e5450f719cd2c25
ref f3eb7d33a4a458dc 19b0d7a7b3ad4eb1 e3fc585c97f5da29 0d45fc74df516802 2f87b7e6bc9e9c04
can fd0b12658b860347 583ff2744f12418b 26f11d7c2c0cf18d 58f513f0eb162e49 49f2d6644ddbcc8b
382d6944b54d120eeb132ec81bcf1e4f5ce47c6e438a72ba770bf6688d79fe42 809861 db1dcffa16bc658b5bd5dac47ed9ea7aeb3e98252f4d6b5097009d45aac009ed 80bc8af5376cf65a67549826f8745e8df2d44ffe8dc5fb38298a8192b0cbb2f9
```

## Comparaisons sur les SHA extraits

La cible ajoute une globale probe_value, la source renomme le paramètre de compute en probe_value. Le témoin JavaScript exporte probeValue dans web/signals/legacy/example.js. Les deux déplacements isolés conservent les octets vers legacy/moved.js ou strict/moved.js.

Même protocole à quatre outils que [la collecte locale](task-004.md) sur cible et trois combinaisons, empreintes recalculées contre requirements et normalisation ci.review.normalized. 68 entrées javac, 68 Checkstyle, 39 TypeScript et 28 ESLint de chaque côté. Aucun diagnostic courant dans ces quatre outils. Profil témoin externe distinct ajoutant no-restricted-syntax sur la déclaration probeValue en warning sous legacy et en error sous strict. Même commande et profil sur chaque côté, listes de chemins vérifiées, comparaison par moves, check_unresolved_moves et classify. Une alerte inchangée sur le déplacement simple, une aggravation sur le passage sous strict.

IntelliJ Project Default sur les cinq projets entiers incluant source seule. Cinq sorties 0, 446/462 chemins confirmés par côté. Le masquage PyShadowingNamesInspection faible apparaît sur la seule combinaison weak. Aucun sur cible, source seule ou les deux déplacements. Les 16 chemins sans preuve suffisante et les niveaux non classés empêchent d’attester la couverture intégrale. Le profil expérimental ESLint n’a pas remplacé celui du projet. Les classements partiels ne prouvent pas le quatrième refus de promotion. Les documents de revue restent vierges.
