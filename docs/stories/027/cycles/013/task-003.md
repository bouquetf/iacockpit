# Tâche 003 — qualification isolée

Mandat de reprise après 012, sur story/027-evidence, base 97325e7bd8df14c89da8e64073d6458e58071605. Vérification du travail local et des fichiers ajoutés. Racine dans un dépôt jetable ea8e04702f27839313dcdb47beef22891e2511e9, arbre fa9a70014b04a40809e8d0acb7f908953fa91301. Les parents synthétiques divergent par deux fichiers Markdown. Aucun changement de produit, de tests suivis ou de branche partagée.

## Prérequis

Dans le dossier local ignoré build/validation/qa13, prepare.py dérive l’image sha256:fcb47890ab09c4e59d02bae082db3acee3ea9b38adf491bb761a9619e15789e1 du runner historique d8a2fb2. Construction sans réseau, contrôles recalculés depuis 925724624989bebcdd92ea7a19b0070b87c75560. Seule différence autorisée, retrait du seuil de zéro avertissement dans web/package.json. Neuf contrôles positifs, rejet de l’ancienne version. Le navigateur reste sha256:7a30fd4b12e9f2fd789cf9e5b4e18f2943cec1eeef0ac662f4348c8979e2523c. Les sous-réseaux distincts sont fournis au lanceur local, sans changement du démon. Ces réglages ne s’appliquent pas au Jenkins permanent.

## Paquet de la première sonde

Commande locale `python -B build/validation/qa13/launch.py` équivalente à une copie de ci.qualify_probe avec revue privée. Code 0, build 1 sur agent2 en 392 565 ms. Tentative 962077bbe20444ed9b1bb575dac449c7. Parents cible 51f1247c6a3753d08bb34d9224b4d06ebb9a75d9 et source 00d5f465122096999df7f5cd37a4886c416e369f. Combinaison 9b91344cfded94008ddd91eda44aa74fbd47abdf, arbre 9aaa5c92a3b0ceff91406dc468734c15e9444d50. Manifeste 291114fbf87977f9c4fb1e5cba3de86636f23648401b3376f637137bb96b19a6. Paquet SHA-256 3ca495b1334a5df8023e4e0011f5d026adf3053f72dddcdfd5bf46114c7470ea.

Six étapes réussies sur chaque passage. Sur la combinaison, 72 tests tools, 16 de boucle et 140 Java dont quatre GatewayBoundaryTest. verifyModules exécuté. Playwright 47 cas et 14 contrôles axe en 67 179 ms, aucune violation, aucun incomplet, aucune trace manquante. Rapports et empreintes relus. Aucun marqueur divulgué ni résidu détecté. Promotion sans revue bloquée, code 2 attendu. Installation supprimée par la sonde après revue.

Complément extra.py isolé sur le même SHA-256, sans port publié. Une première restitution a échoué sur un caractère Unicode. Nouvelle sortie compatible Windows, 10 cas réussis en 5 s. Sur ordinateur au clavier et au pointeur, 503 différé et 412 suivis de GET 200 ou 503, un PATCH avec If-Match 7, brouillon et alerte, focus dès la première trame, Tab puis Maj+Tab, contraste minimal 5,0017 sur neuf trames par cas. Trois cas clavier à 320 px et un changement de projet avec refus tardif sans transfert du brouillon ni du focus. Le retour après succès est couvert par le profil principal.

## Comparaisons

Selon [le protocole](analyse.md), collect.py lit les deux archives dans des conteneurs distincts sans réseau. Les huit exports rapprochés par compare.py de `ci.evidence --requirements` et de review.normalized ont les couvertures attendues. Aucune occurrence dans les cinq catégories pour les quatre outils. javac 25 et Checkstyle 10.26.1 couvrent chacun 68 fichiers, 37 659 puis 38 438 ms pour Gradle. TypeScript 5.9.3 couvre 40 fichiers, 1 768 puis 1 876 ms. ESLint 10.17.0 couvre 28 fichiers, 1 581 puis 1 546 ms. Ce résultat porte uniquement sur cette tentative. Les prochains builds exigent leurs propres preuves.

## Quatre refus indépendants

La sonde launch.py negative (mode --boundaries) se termine avec le code 0. Chacune des trois sources passe avant le refus de la combinaison. Le résultat de promotion est FAIL sur chaque témoin.

| Tentative | Combinaison | Étape et motif |
|---|---|---|
| 2f5d03bbd5174e26bc824fbdcd913765 | 79377b6d152812e513b2c4a5f0e34a8be3c39b84 | quick, cycle, 32 360 ms |
| 1884498ff1884a56b7eb17c5d168cebe | 3e186c87ca1972722b72ebb5a6288b9770f5365b | quick, dépendance interdite, 50 480 ms |
| 55edef3c1da54f69a19f1b78734d9bc3 | 3a55381e39f79a3dee1ecfff54e71929b0cd6135 | java, violation de frontière, 32 247 ms |
| 7790916c68bd4e94912091afdda2a362 | 650e6cb1c03f4f97ba9a1efa4e13be552df5080e | quick, échec de commande, 55 378 ms |

Quatrième essai via fourth.py, code 0. Sur la base commune, la cible renomme une constante exportée, la source lit le nom initial. lintcheck.py exécute ESLint hors réseau sur les deux parents et la combinaison. Zéro erreur sur les parents. Avertissement no-undef accepté sur la source, inchangé après déplacement. Une erreur no-undef supplémentaire sur la combinaison. Jenkins publie un échec générique sur cette même révision. Les cas faible et aggravé restant un avertissement sont des contrôles de politique sur données synthétiques, distincts des analyses ESLint.

## Installation concurrente et build retenu

Mode launch.py concurrent, équivalent à --concurrency --review-seconds 1800. Trois admissions, reprise de l’observateur, trois succès. Les valeurs sont en millisecondes. L’attente du build et celle de l’agent partent de l’accusé local. Pour review, le build a démarré avant cet accusé.

| Tentative | Branche | Détection | Admission | Attente build | Attente agent | Jenkins | Étapes cumulées |
|---|---|---:|---:|---:|---:|---:|---:|
| c2a1891e6c65441692a1d8a6861c3d48 | main | 89 | 143 | 6 | 601 | 226376 | 204342 |
| c05a4482aa4140a78ad5030a35baff91 | review | 118 | 156 | indisponible | 552 | 226338 | 204393 |
| 674e641673374caca6dda543071bb992 | main | 66 | 80 | 226193 | 226324 | 375028 | 313680 |

Une exécution maximum par branche et deux au total. Les deux premières partagent le même début, puis la troisième commence 245 ms après la fin de la première. Séparation observée simultanément pour les runners, applications et navigateurs. Pas de marqueur divulgué, accès croisé, saturation détectée par la sonde ni ressource résiduelle des builds. Maximum mesuré de 2 746 372 096 octets mémoire et 864 732 Kio temporaires par runner. Pic estimé sur un intervalle CPU de 4,08 cœurs sur review avec quota Docker à 4, indicatif. Sur le build retenu, pic de 3,87 cœurs.

Jenkins main 2, agent2, tentative 674e641673374caca6dda543071bb992. Cible 56ad8c76b36ae1f46d613ab67d3f977fc8b79306, source fc241ac43b287e5cc582f2f6c576c06e9e3c2026, combinaison 270e4ceacd372ac03f94dd0003bcd3f467168c94. Manifeste 48d9de4ee942ab928a42a36093d52760d1f23763306fa42fde6bd9cbc2952c65, paquet a3463a94e8095539f46628fb8b4739579ce1ca2da3ff691979e122d95f0c3428. Douze étapes vertes, dont sur la combinaison 80 tests web. Les trois paquets comptent chacun 47 cas et 14 contrôles axe, zéro violation, incomplet et trace manquante. Les dix cas complémentaires ont été rejoués sur le paquet retenu en 5,2 s avec les mêmes résultats, y compris les six minima de contraste supérieurs à 5. Les quatre paires d’exports ont été régénérées sur cette tentative avec les mêmes couvertures et zéro diagnostic. Gradle 35 034 et 36 858 ms, TypeScript 1 766 et 1 844 ms, ESLint 1 569 et 1 580 ms.

Droits du dossier privé limités au propriétaire, au compte courant, au système et aux administrateurs. tamper.py sur copies du build vert avec un autre build vert, quatre refus de promotion.inputs confirmés pour rapport et paquet étrangers avec empreintes recalculées, manifeste permuté et cible déplacée. Relecture de l’original inchangé. Sans revue, promotion BLOCKED code 2. Contrôle du diff de ci, tools, src, web et build.gradle.kts contre la copie figée, aucun changement.

Le relecteur indépendant preuve13, contexte vierge sans accès aux conteneurs, a reconstitué l’arbre, rapproché les journaux, les huit XML, les inventaires, les essais et les mesures. Il atteste pour le seul test technique local le document de 36 901 octets. SHA-256 reçu séparément 6f649248aaf4005319588f1e23bddfd314327f7d95e957a09e3d6f9bc7ed6377. Nouvelle vérification avant copie dans le dossier reviews privé. La commande `python -B -m ci.evidence --config "$h/monitor.json" --promotion --review-sha256 $digest $id` a recontrôlé les pointes et retourné Promotion PASS, code 0. Aucune autorisation de déploiement ou de fusion. Fermeture volontaire de la fenêtre et nettoyage de l’installation, sonde de concurrence code 0.

## Clôture de la vérification 003

De 09 h 49 à 10 h 35, `python -B build/validation/qa13/suite.py` a chargé via unittest les six modules ci.test_build, ci.test_broker, ci.test_ci, ci.test_runner, ci.test_python_checks et ci.test_cluster sur les contrôles du worktree. Pour les fixtures bf0c614, image historique immuable d8a2fb2 et mêmes règles réseau isolées. 149 tests réussis en 2 752,797 s, aucun ignoré, code 0. Annulation avant et après délai, redémarrage de l’observateur, droits Jenkins, seize défauts en quatre groupes, nouvelle lecture après perte d’agent et rejeu 2103ee271d0b4853bc907fd016be626a. Empreinte du paquet rejoué f0f34470e034eeabb988e59b71441f9e7cc2e7f27c89a85918889209e467469c. Inventaire final des conteneurs, volumes, réseaux et images de projet sans correspondance pour les 70 préfixes des journaux, plage dédiée libérée. Images de confiance conservées. `python -B tools/workflow.py` et option --story 027, code 0.

Avis favorables increment13 et nonfunctional13, conditions finales levées. SOLID sépare consultation, décision et comparaison. DRY réutilise verified_passes et diagnostics.classify. KISS conserve trois verdicts. YAGNI limite la promotion à une décision locale. Fragilité des substitutions textuelles de la sonde complémentaire si le test source évolue. [Matrice des 40 références](matrice.md). Aucun produit modifié pendant 013. [Tâche terminée](../../story/task-003-done.md) sans changement de contenu. Pour la documentation, distinguer attente du build et attente de l’agent, preuves facultatives et refus du même build.
