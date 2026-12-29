# Requalification de la story 063 après report sur master

Le [bilan initial](bilan.md) porte sur les six critères de la base `0178e43`. Ce complément couvre les sept critères de la [story actuelle](../../story.md) après report de `32bde865581af3282bb43a669e182a3bb473d6b6` sur `ed72bdb40834d1fbf27ebb771feff35be9cc949f`. Le répertoire `ci` a pour objet Git `4d800fa73370730adafbea2acacc21aae7d291f5`, vérifiable avec `git rev-parse HEAD:ci` sur le candidat. Les témoins utilisent l’image de test `sha256:f8801727d0f633af81e4badc9f0f68d1c03d9cd51410cc9a47a8027967485dbd` dans des installations Jenkins temporaires.

## Résultats locaux

Les 226 tests de régression réussissent, ainsi que les assertions Groovy de `ci/jenkins/report_test.groovy`, le contrôle de syntaxe du collecteur Node et les cinq essais Jenkins ci-dessous. Les incidents provoqués ont le verdict attendu.

| Essai | Critères et observations |
| --- | --- |
| `ClusterTests.test_real_cluster` | 1 et 6. Historique, branche, SHA et synthèse des métadonnées sans exécution de tests. |
| `ClusterTests.test_adopt_previous_unmarked_jobs_only` | 7. Reconnaissance de l’ancien pipeline, refus d’un marqueur incompatible. Les tests de migration couvrent les deux jobs et les deux modes. |
| `ClusterTests.test_stage_replies_and_offline_diagnostics` | 2, 5 et 6. Réponses du courtier, blocages, diagnostics hors ligne et contrôle des preuves. |
| `BuildTests.test_cancelled_between_stages` | 2 et 5. Rapport incomplet après interruption et poursuite des traitements. |
| `BuildTests.test_build_checks_history` | 1 à 7. Branche A, branche B, relance de A comparée au premier build de A, puis master sans référence partagée. Contrôle des liens d’étapes dans les deux jobs, de la cible et de la réutilisation en avance rapide. Couvertures Java et web, échec Java détaillé, droits par job, arrêt des agents, expiration des pièces et conservation du verdict. |

Le modèle Groovy exclut aussi un dépôt ou profil différent. Les tests des collecteurs contrôlent les suites, les totaux et l’expurgation. Les journaux privés de la livraison figurent sous `build/delivery063` dans le dépôt principal (`reg-final.log`, `groovy.log`, `finalcluster.log`, `finalhistory.log`, `history-ok.log`, `render.log`, `touch.log`).

Lors du premier passage, l’admission ou l’exécuteur était indisponible dès le contrôle rapide du témoin rouge. Le statut bloqué a fait échouer le test. La reprise intégrale de la séquence dans une installation neuve a atteint l’échec Java attendu, sans changement du produit ni des assertions. La cause du blocage initial reste indéterminée.

## Accessibilité et limites

Playwright 1.66.1 a parcouru les rapports de métadonnées, d’interruption et d’échec au clavier et au pointeur à 320, 412, 1280 et 1440 px CSS. Sur ces pages et le rendu de comparaison, axe 4.14.1 ne relève aucune violation ni résultat indéterminé aux quatre largeurs. Le contraste mesuré dépasse 8,89 pour 1. Trois essais complémentaires à 412 px en portrait ont utilisé `tap()` avec `(hover: none)`, y compris pour ouvrir le diagnostic de l’échec.

Le zoom natif et la restitution vocale physique restent non mesurés. La répétition complète du déploiement TEST de la 070 est hors de cette recette. Aucun changement de l’installation permanente. La validation Jenkins de confiance sur le SHA publié et la décision de fusion restent distinctes de ces essais.
