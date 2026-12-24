# Story 031 — cycle 005 — GO avec réserves

Le 24 décembre 2026 de 14 h 46 à 15 h 11 CET, environ 25 minutes dont six d’[audit indépendant](../../validation/2026-12-24-1511-e1d4fa6/index.md). Tentative 2 sur 2. Le [résultat](resultat.json) indique RENDRE_AVEC_RESERVES. Les dix tâches sont terminées. Les six alertes du [cycle 004](../004/bilan.md) ont disparu. Aucune pause technique ni nouvelle tâche.

## Valeur et conception

Les chemins de lecture protègent les données après transfert de propriété et la passerelle revérifie les droits avant rejeu. En cas de panne, l’utilisateur peut reprendre son brouillon. Une écriture concurrente gagne, l’autre est refusée. Résultat, audit et événement sont validés ensemble.

Les corrections portent sur [la lecture du propriétaire](task-008.md), [les espions sur les instances réelles](task-009.md) et [la source de données du test de migration](task-010.md). Une reprise de 010 a éliminé un avertissement intermédiaire. La [comparaison finale](task-004.md) confirme la résolution de B02 et B06 à B08. Le contrat HTTP reste stable. La lecture dépend encore du schéma des projets.

## Vérifications et limites

Sur story/031-gateway à e1d4fa6 avec incrément local, les [contrôles du cycle](suivi.md) ont réussi sous JDK 25. Le build de 75 s inclut 140 tests Java, dont 93 également exécutés en ciblé en 37 s. Vitest a validé 76 tests et Chromium 41 parcours. Six rapports axe sans violation. GW-01, GW-02 et CONC-01 satisfaits. Aucun gain de latence démontré.

L’audit a réutilisé ces preuves et huit inspections antérieures sur fichiers inchangés. Les 170 empreintes produit concordent. IntelliJ conserve 50 avertissements antérieurs, dont 14 sur le périmètre, deux résolus depuis la base Git, aucun nouveau ou aggravé. Certaines passes de revue ont partagé un contexte. Isolation effective et plugin PowerShell spécialisé non attestés. Aucun dépassement relevé.

## Décision de livraison

[Guide utilisateur](../../../../functional/031.md), [guide technique](../../guide.md) et [journal des nouveautés](../../../../../CHANGELOG.md) actualisés. Aucune correction obligatoire restante. Zoom à 200 % et annonces vocales restent à vérifier à titre facultatif. Jenkins sur le futur commit et contrôles du candidat linéaire relèvent de la livraison. Aucun commit ni publication.

Autoriser la préparation de la livraison avec ces réserves, demander les vérifications complémentaires ou mettre en pause ?

## Livraison du 24 décembre 2026

La [PR n° 7](https://github.com/bouquetf/iacockpit/pull/7) a été intégrée dans `master` après accord explicite. Jenkins isolé, job `review` n° 1, tentative `cad3831ce3c64698a76b1bf3842f2133`, a rendu SUCCESS avec six étapes PASS sur `06bf203873240ff0a1c340961210f80e31afd70d`. Après rebase, l’arbre de `b0596607ed54a3e17b8f762b6625023b6052dda7` est identique. Les contrôles à 200 % et au lecteur d’écran ont été écartés par décision utilisateur et restent non vérifiés.
