# Cycle 020

## Décision et documentation après validation

L’[audit indépendant](../../validation/20261222-010440-a9341fc/index.md) conclut à GO avec réserves. Les contrôles strict, missions et plan sont passés. La [décision](resultat.json) du 22 décembre à 01 h 16 confirme huit clôtures et aucune tâche restante. Le contrôle a porté sur le contenu local, dont huit fichiers non suivis sous src et web. Le profil de l’IDE et l’index Git sont préservés. Les horaires individuels détaillés des qualifications ne sont pas tous consignés. Les contrôles coordonnés se sont déroulés entre 00 h 55 et 01 h 04 avant audit.

Après décision, story-docs actualise le [guide utilisateur](../../../../functional/001.md) et le [journal des nouveautés](../../../../../CHANGELOG.md). Le [guide technique](../../../../guides/gestion-projets-actions.md) précise la différence entre espace ordinaire et insécable dans le cas du nom de projet. Le correctif et les empreintes de l’audit décrivent l’état avant ces trois ajustements documentaires. Aucun changement de programme après contrôle.

Les parcours vérifiés dans web/tests/e2e/workflow.test.ts et ui.test.ts couvrent le renommage, la confirmation et la répétition de la liaison. La perte d’une réponse PATCH action peut conduire à un conflit avec sa propre modification. Le guide indique de comparer les versions. Ce scénario n’a pas été rejoué. Les essais manuels au lecteur d’écran restent facultatifs. Le script changelog.py 001 puis son option --check ont rendu 0. Tous les liens locaux des trois documents sont résolus, aucun diagnostic à la volée dans build/validation/docs020.json, git diff --check réussi. Aucun commit ni publication distante.

## Vérification UI et dernières clôtures

ui20 (qa_execution) a exécuté une seule fois `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` le 22 décembre de 01 h 00 min 32 s à 01 h 03, code 0. Voir build/validation/ui020.log et iac-ui-99f6a8ef83af/results.json. Les 37 parcours Chromium passent, sans omission ni instabilité, avec 37 traces non vides et six contrôles axe sans violation ni résultat incomplet. Les états couverts ne constituent pas une certification manuelle. Docker a réutilisé des couches. Son message de progression sur stderr ne signale pas d’échec. La pile isolée a été nettoyée.

Relectures favorables pour 060, 061 et 055, clôtures prévues dans cet ordre. Auteurs et relecteurs distincts pour chaque tâche. Les examens en lecture seule de tâches indépendantes ont pu se recouvrir, les sorties Gradle du projet sont sérialisées. Les résultats Python antérieurs restent ceux de 012 sur scripts inchangés.

## Incidence des inspections

Les décisions sont consignées dans [047](task-047.md), [048](task-048.md), [051](task-051.md), [052](task-052.md) et [059](task-059.md). Le correctif cumulatif build/validation/correctifs001-020.patch couvre 45 fichiers, vérification inverse à blanc réussie. Empreinte SHA-256 identique à 018, 5C33B0DD96FA827672345D9862EDCDA6591BBCD0B9AEF285D4A08315E19D1910. Aucun changement de profil. Les mesures de lot ci-dessous précèdent les renommages.

| Périmètre | Sévérité et source | Qualification |
| --- | --- | --- |
| Java | 136 WARNING du lot actif 018, aucune erreur | Voir 047 et 048. 57 fichiers vierges à la volée en 019. Les 115 alertes non reproduites ne sont pas déclarées corrigées. Les 21 communes ont été vérifiées sur les usages. |
| Anciens rapports | 40 WARNING de liens, ide018/link-targets.json | Les 21 cibles renommées existent. Navigation historique affectée, aucune référence applicative. D’autres liens historiques peuvent être touchés par les clôtures de 020. |
| Exemples HTTP | Zéro alerte technique dans le lot 018 avec les profils choisis. Neuf WARNING à la volée après les deux renommages, http020.json | Huit dans 051, une dans 052. Toutes indiquent une sélection absente. Resélectionner task-051 et task-052 dans Run with si nécessaire. Les environnements fictifs restent fournis. Aucune requête envoyée. |
| Outils externes au changement | 2 ERROR dans les thèmes talk-deck des deux copies de skills, 8 WARNING et 34 faibles dans les skills, 3 faibles dans workflow-dev.html | Ces fichiers ne sont pas utilisés par le produit ni modifiés par la story. Le projet entier ne peut pas être annoncé sans erreur. |
| Schéma de configuration à la racine | 4 WARNING de référence à node_modules dans openapitools.json | Résolution du schéma par l’éditeur hors du dossier web. Aucun effet constaté sur les deux générations complètes. |

Les diagnostics linguistiques sont distincts. Pour les contrôles de génération voir [052](task-052.md). Pour les profils et les limites de comparaison voir [019](../019/suivi.md).

## Vérifications Java et préparation des clôtures

Le 22 décembre de 00 h 56 à 00 h 59 à la racine avec Temurin 21, les commandes suivantes ont chacune rendu 0. Journaux, codes commands020.log et XML des dossiers correspondants sous build/validation. Les groupes se recouvrent, sans échec, erreur ni omission.

| Commande | Preuve | Résultat |
| --- | --- | --- |
| `.\gradlew.bat test --tests '*ResourceTest'` | resource020 | 64 |
| `.\gradlew.bat test --tests '*GatewayTest' --tests '*ActionResourceTest' --tests '*ProjectResourceTest'` | gateway020 | 83 |
| `.\gradlew.bat test --tests '*ActionServiceTest'` | service020 | 3 |
| `.\gradlew.bat build --warning-mode all` | build020 | 13 suites et 98 tests exécutés, Checkstyle à jour |
| `docker compose config --quiet` | commands020.log | conforme |

Aucun avertissement du compilateur ou de Gradle. La JVM des tests rappelle la restriction du partage de classes après extension du classpath de démarrage, déjà signalée en 013. Diagnostic de la VM sans effet constaté sur les tests. Les relectures indépendantes de 047, 048 et 051 sont favorables. Renommer ces trois tâches et le seul exemple associé à 051 après vérification des empreintes. Les décisions ultérieures figurent dans les reçus correspondants.

Bilan [019](../019/bilan.md) transmis, reprise explicitement demandée avec [nouveaux seuils](qualite.md). Branche story/001-projets-actions à a9341fc, base master 494158b. UI obligatoire. Correctif cumulatif build/validation/correctifs001-018.patch vérifié à blanc. Préserver les changements locaux dont les deux fichiers .idea indexés, le profil local, les réglages SQL et les documents extérieurs à 001. Aucune publication Git. Dernier [audit](../../validation/20261222-003643-a9341fc/index.md).

Phase de qualification des huit tâches dans l’ordre du plan. Leurs reçus individuels enregistrent les relectures et les renommages. Les contrôles communs portent sur les sources inchangées de 018 et 019. Pas de connexion à la base utilisateur ni d’envoi depuis les exemples.
