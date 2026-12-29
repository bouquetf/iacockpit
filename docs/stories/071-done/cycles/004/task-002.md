# Tâche 002 — Recette permanente J04 du 29 décembre 2026

Sur `iacockpit-ci`, la recette et le contrôle de repos donnent `PASS` sur le
master intégré `8eb77e1ef95d072d574dbf57ff3028b689205c57`.
Le coordinateur confirme deux accords explicites distincts, pour la bascule
puis pour le retrait des 27 volumes inventoriés. Ce reçu complète
[J04](../../validation/2026-12-29-134502-7700bd5/J04.md) et le
[plan](plan.json). La décision de clôture relève de la revue indépendante.

## C1 et C2 — Inventaire et attribution

Le [premier relevé](../001/inventaire-initial.md) trouvait trois contrôleurs
locaux, six agents et un groupe de volumes isolé. Les lectures anonymes
renvoyaient HTTP 403. Le relevé autorisé initial confirme sur le port 18080
un registre v4, zéro observateur, une file vide et 65 tentatives.
Les trois scripts actifs étaient limités aux métadonnées (`legacy-metadata`).
Après bascule, le [contrôle permanent](../../../../../ci/migration_receipt.py)
compare les scripts chargés aux empreintes attendues des deux pipelines.

| Groupe | Port initial | Volumes initiaux | Avant retrait | Après retrait |
|---|---:|---:|---|---|
| iacockpit-ci | 18080 | 7 | 3 conteneurs, 3 réseaux, 9 volumes | conservé |
| closure026 | 18126 | 9 | 9 volumes seuls | retirés |
| ci025-e502c58f961a436b8ce7da6beec042b2 | 58474 | 9 | 9 volumes seuls | retirés |
| ci025-83e5867bfd494c36aace368097cb41c9 | aucun | 9 | 9 volumes seuls | retirés |

Les deux anciennes piles actives avaient déjà perdu leurs conteneurs et
leurs trois réseaux chacune avant le retrait. Le troisième groupe était déjà
résiduel. L'attribution du retrait repose sur les groupes, rôles et empreintes
comparés aux archives. Les extraits ne détaillent pas toutes les versions
logicielles ni la provenance historique de chaque qualification.

## C3 et C4 — Répétition, sauvegarde et bascule

Le [cycle 003](../003/task-001.md) détaille les 91 contrôles distincts sur
copies, les commandes, les journaux et la portée des exécutions parallèles
sur la base `7700bd5` avec JDK 25. Codes 0 sans omission pour les 22 tests
de `python -B -m unittest -v ci.test_migration`, le test cluster de
restauration, les 62 contrôles CI, sync et cluster via `cluster.py` et les
six tests de `python -B -m unittest -v ci.test_qualification`.
Les interruptions après sauvegarde puis modification ont chacune donné
lieu à une restauration sur volumes neufs et deux rejeux sans duplication.
Les essais couvrent les témoins étrangers et le refus en cas de reprise
d'activité ou de preuve manquante. Voir les [preuves de transition](integration.json).

Sur cible, capture, sauvegarde et restauration ont la même empreinte
`4f0cd9603d13119353c78c03aa07044e6f35d2dffbe5d7a4df7ede3dea694062`.
Cette égalité précède le contrôle d'archivage après bascule.
Les jobs [main](http://127.0.0.1:18080/job/main/),
[master](http://127.0.0.1:18080/job/master/) et
[review](http://127.0.0.1:18080/job/review/) restent référencés et désactivés
avec respectivement 0, 65 et 0 builds. Le registre passe en v7.

## C5 — Trois builds réels et recréation

| Référence et build | SHA demandé | Résultat | Détection / attente agent / durée (ms) |
|---|---|---|---|
| [acceptance/071-combined #3](http://127.0.0.1:18080/job/iacockpit-branches/3/) | `488c26c2f5f979ebf827d64bcffdf8d2a617b93b` | SUCCESS | 202 / 232 / 441132 |
| [acceptance/071-red #4](http://127.0.0.1:18080/job/iacockpit-branches/4/) | `22e6a14460ad9e104998e19887d49e7c10ff983c` | FAILURE volontaire | 397 / 247 / 138173 |
| [master #1](http://127.0.0.1:18080/job/iacockpit-master/1/) | `8eb77e1ef95d072d574dbf57ff3028b689205c57` | SUCCESS | 573 / 581 / 291503 |

Après Admission, les deux succès passent quick, java, web, contract, build,
package puis Verify evidence. La branche rejoue les six étapes en mode
combiné avant vérification. Les rapports indiquent 45 cas et 13 audits par
succès. Le témoin échoue au test Java après quick, sans qualification,
paquet promu ni TEST. Empreintes SHA-256 des manifestes et paquets vérifiés

- #3 — `e5b6705f8bb20bb4b28763e9de0a5d7ac7cd2a673705da5e011f6529f09c0616`
  et [TEST branche](http://127.0.0.1:49680)
  `098523f4d4cc12051d8806bab9a5ffaaa173804e604c40e3209dd142e91b588b`.
- #4 — `708a4a347bf057f226a351ee28e863fcaf79d4c394a03afb232a320678a91125`.
- Master — `26bb724e6ddaf12e39c3771bf53b1b8cc31a21e04f799a235d116970c66c3dd5`
  et [TEST master](http://127.0.0.1:59760)
  `863fdb3d4fc7dc3213659f3262569bfb83f1a831c0255f33398fdb23b9252912`.

Les cinq intervalles mesurés en millisecondes Unix donnent un pic de deux,
sans chevauchement sur une même branche ni sur un même agent.

| Branche | Agent | Début inclus | Fin exclue |
|---|---|---:|---:|
| acceptance/071-green #1 | agent1 | 1798554656316 | 1798554948460 |
| master #1 | agent2 | 1798554656316 | 1798554947127 |
| acceptance/071-red #2 | agent2 | 1798554947175 | 1798554994014 |
| acceptance/071-combined #3 | agent1 | 1798555093619 | 1798555534427 |
| acceptance/071-red #4 | agent2 | 1798555093805 | 1798555231682 |

Les deux essais précédents (#1 vert, #2 rouge) expliquent les cinq nouvelles
tentatives. La détection se mesure à la reprise du lanceur après pause.
Les trois durées restent sous 30 minutes. Les 12 échantillons couvrent
app, browser et runner sans garantir une observation continue de l'isolation.

La recréation du contrôleur (`6ff87d76` puis `89683435`) a coïncidé avec
un redémarrage de l'hôte. Le contrôle `check_restart` confirme image, ports,
volumes, identifiants réseau, registre et historique stables. Avant et après,
un observateur, file vide, 70 tentatives dont 65 historiques, quatre builds
de branches et un de master. Aucune double admission observée.
Les deux TEST ont retrouvé leurs réseaux, ports et paquets, avec contrôles
de santé, version et fonctionnement réussis. **Leurs bases éphémères ont
redémarré vides.** La continuité des données TEST n'est donc pas établie.

## C6 et C7 — Retrait ciblé et repos

Le premier contrôle de repos signale les résidus. La revue `j04result`
confirme la cohérence de la recette et demande de conserver les volumes.
Après accord distinct, faute de conteneurs, la comparaison directe en
lecture seule avec trois archives privées a remplacé la simulation sur
piles actives. Nouvelle vérification des empreintes avant retrait sans
forçage, précontrôle `PASS`. Chaque groupe comptait les neuf rôles
`cache1/2`, `key1/2`, `mail1/2`, `state` et `work1/2`.

| Archive | Entrées | SHA-256 |
|---|---:|---|
| closure026 | 1658 | `f3f8704a8fcec295eb3e3b7d22568a05fa16757e2984dbc127778d62c1039bee` |
| ci025-e502… | 1599 | `75461dea9235d4819e8c003821e26e46f273e9db962bbf1f0d6ef86e64e00c76` |
| ci025-83e5… | 1528 | `f2a7b6f8f5e5b663dfd8415d3cd6c34687cc39dd91c777f3f8e25bdbc12c857c` |

Les 27 volumes retirés correspondent exactement aux trois listes. Aucun
retrait différé sur cet inventaire. Il reste un seul projet CI permanent,
un contrôleur sur 127.0.0.1 sans exécuteur et deux agents à un exécuteur.
Depuis l'état initial, les écarts permanents concernent mail1/2, les réseaux
lane1, lane2 et ui, le contrôleur et les agents. Aucun changement de ces
ressources pendant le retrait. Seul `binding` varie dans le registre, en
lien avec un arrêt de la surveillance puis sa reprise.

Les 75 ressources tierces restent stables pendant le retrait. L'empreinte
agrégée incluant les TEST avait changé auparavant. **La conservation
individuelle de chaque ressource tierce sur l'ensemble de la migration
reste invérifiable avec ces extraits.**

## Traçabilité

Mission [receipt071](missions.json), GPT-6, début vers 16 h 19 CET, moins de
dix minutes. Seul fichier écrit, `cycles/004/task-002.md`. Lecture locale
avec PowerShell et Python, sans appel aux services. Aide
`python -B -m ci.migration --help` et rapprochement hors ligne
`python -B -c` par assertions, code 0. Pièces locales sous
`../../build/j04/` depuis la racine du worktree, non publiées

- `before-restart.json`, `receipt.json` et `final.json` contiennent les mêmes
  trois builds, consoles et manifestes compris. Champ `receiptSha256`
  `b67b4b50ee05f6186bbc1d06f46e327e970a90a5c4ebb8609918fa8f3831dfce`.
- `measurements.json`, `retention.json` et `retirement.json` permettent de
  recalculer le pic, de comparer les paquets TEST et de rapprocher les
  volumes. Le bilan `bilan-j04.md` précise les limites de la reprise.
  Champ `finalDigest`
  `81a5cd34a90e8b727c2cc382f9f4142d89f2a858e3315fbc5e24bbc142326760`.

Les codes de sortie des opérations réelles ne figurent pas dans ces pièces.
Les valeurs PASS sont les verdicts enregistrés. Cette mission ne rejoue
ni les suites historiques ni les opérations du [guide CI](../../../../../ci/README.md).


## Complément du coordinateur après relecture

Les deux accords de fusion ont précédé les intégrations vers master. Les
[reçus de transition expurgés](integration.json) rapprochent les journaux
Jenkins des PR [67](https://github.com/bouquetf/iacockpit/pull/67) et
[68](https://github.com/bouquetf/iacockpit/pull/68) des états MERGED.
Les deux SHA de tête ont obtenu SUCCESS et PASS. Leurs arbres sont
identiques à ceux des commits intégrés respectifs. Le périmètre de la
bascule couvrait le contrôleur permanent et les deux promotions TEST.
Après restitution de la recette, l'accord de retrait a porté sur les
27 volumes de [l'inventaire](retention.json) exclusivement. Les trois
listes de neuf noms correspondent exactement aux [retraits](retirement.json).
Les accords sont consignés ici sans reproduire la conversation.

Le [relevé des témoins](witnesses.json) établit l'identité des empreintes
tierces avant suspension, pendant la pause et après bascule, avant création
des TEST. Jenkins 2.580.3 et Docker 29.9.2 ont été relevés au contrôle
final. Les trois conteneurs personnels et le volume de la base préexistent
à la migration. Ils se sont arrêtés ensemble à 14 h 52 UTC lors du
redémarrage. Aucune relance personnelle. L'empreinte globale inclut les
TEST et les états des conteneurs. Elle reste identique entre le reçu
après reprise et le contrôle actuel. Une comparaison individuelle exhaustive
sur la période du redémarrage reste impossible. Les témoins synthétiques
du cycle 003 ont été contrôlés séparément.

Après correction locale du lanceur Windows, le [contrôle](closing-check.json)
a confirmé les deux TEST, le repos, le script désactivé de l'ancien job
master et ses 65 historiques inchangés. L'empreinte XML globale de ce job
a évolué pour une raison indéterminée. Le registre diffère uniquement
par deux arrêts depuis la recette. Les contrôles de recette, de repos,
de retrait et de rapprochement final ont terminé avec le code 0.
Les 52 tests de surveillance et synchronisation ont réussi en 45,094 s
avec python -B -m unittest ci.test_ci.MonitorTest ci.test_sync après
levée de la restriction du bac à sable sur les fichiers temporaires.
