# Story 064 — Cycle 002 — GO avec réserves facultatives

Le 30 décembre 2026 de 00 h 53 à 01 h 30 environ, soit 37 minutes. Tentative 2 sur 2, sans reprise corrective supplémentaire. Le [résultat](resultat.json) indique RENDRE_AVEC_RESERVES. Aucune cause récurrente, aucun dépassement du délai ni blocage externe. Le cycle autorisé est terminé.

## Valeur et réalisation

Le [cycle 001](../001/bilan.md) avait démontré la restauration sur cible neuve. Quatre défauts empêchaient encore de garantir la couverture des données avant remplacement et le nettoyage après interruption. Les quatre tâches P1 du [plan](plan.json) ont été réalisées successivement par fix_backend, sans échec final ni report. La [tâche 001](../../story/task-001-done.md) a été revalidée avec elles.

| Constat et tâche clôturée | Effet pour l’utilisateur | Reproduction puis correction |
|---|---|---|
| B01 · [002](../../story/task-002-done.md) | La mise à jour refuse les sources, surcharges et migrations non couvertes avant remplacement. | [18 refus manquants sur 4 tests, puis 7 réussites](task-002.md) |
| B02 · [003](../../story/task-003-done.md) | Même sur base vide, la dispense dépend de la vérification du volume de catalogue. | [8 échecs sur 4 tests, puis 4 réussites et sonde Docker concluante](task-003.md) |
| B03 · [004](../../story/task-004-done.md) | Le manifeste identifie l’image Compose par son identifiant immuable. La provenance des paquets promus reste contrôlée séparément. | [2 tests en échec, puis 5 réussites](task-004.md) |
| B04 · [005](../../story/task-005-done.md) | Après une réponse Docker perdue, le nettoyage retrouve les ressources de la tentative, préserve les identités incertaines et conserve le diagnostic initial. | [4 écarts et 2 erreurs, puis 6 réussites et contrôle du refus de mise à jour](task-005.md) |

Ces liens remplacent pour la consultation les anciens noms de tâches du bilan 001. L’[audit intégral](../../validation/20261230-0129-a9f96ce/index.md) confirme la levée de B01 à B04 et les cinq critères. Aucun constat bloquant persistant, nouveau ou en attente de vérification. Aucune tâche ouverte ou créée.

## Vérifications

Sur story/064, base a9f96ce, le [suivi](suivi.md) confirme un contenu applicatif identique entre 01c1857d et ede3b359 après renommage de la tâche 005. Les relecteurs indépendants ont utilisé les preuves du cycle sans relancer les suites. La vérification de l’aide vient du [reçu 001](../001/task-001.md). Le rapport exploitable de la finale r6 a été conservé. La nouvelle réservation r18 a été exécutée une seule fois.

| Contrôle renouvelé | Résultat |
|---|---|
| Récupération et déploiement simulé | 33 tests en 27,509 s et 16 en 0,276 s, tous réussis et inclus dans la finale |
| Suite Python complète sans cache | 222 tests réussis sans omission en 263,541 s. Suite et lanceur au code 0 |
| Diagnostics errors-v1 | Aucune erreur ni alerte sur 36 fichiers de référence et 41 candidats |
| Recette isolée PostgreSQL 17 | 27,850 s. Écriture concurrente bloquée. Lecture et suppression refusées à TEST. Témoin intact après deux pertes de réponse. Aucun volume ni conteneur iac064 avant ou après |

Après interruption de la copie B, la copie A a permis de retrouver sans la source les données, liens, historiques et fichiers. Les comparaisons après redémarrage sont conformes. Les [seuils](non-fonctionnel.md) sont satisfaits dans ce scénario. L’audit rapproche 17 obligations produit et 8 règles du workflow. Aucun écart de mandat signalé. Contextes distincts, isolation effective non attestée par le seul [registre](missions.json), coûts inconnus.

Les références Git et le registre Flyway étaient synthétiques. Le paquet et la provenance des images ont été simulés. Aucune bascule ni lecture par l’application réelle. Build Java et navigateur hors périmètre pour cet outillage Python. Inspection JetBrains non mesurée.

## Documentation et réserves

Le [guide fonctionnel](../../../../functional/064.md) et le [journal des changements](../../../../../CHANGELOG.md) ont été vérifiés après le verdict. Utiliser le port 8080, garder le catalogue stable et protéger les copies locales en clair. Si Docker termine une création après le dernier inventaire, vérifier manuellement les identités avant tout retrait.

Aucune correction obligatoire. Les [pistes facultatives](limites.md) concernent notamment la durée du verrou, la mémoire et l’espace sur gros historiques, la conservation des copies interrompues, le chemin du reçu de déploiement et les assertions du manifeste. Aucun délai de reprise garanti. La remise en service complète relève de la story 065.

## Décision demandée

Souhaitez-vous autoriser la préparation de la livraison de story/064 vers master avec ces réserves ou maintenir la pause ? Toute reprise exige un objectif et un accord explicites. Le verdict local n’autorise ni publication, ni fusion, ni déploiement.
