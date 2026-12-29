# Story 070 · Cycle 001 · NO GO

**Tentative 1 sur 2. Décision proposée CONTINUER soumise à accord.** La décision de promotion écarte un master valide et peut retenir une branche dont la cible vient de changer. Aucun passage indu en TEST démontré. Premier cycle, sans validation antérieure. Le [suivi](suivi.md) couvre environ 63 minutes le 28 décembre 2026 de 15 h 30 à 16 h 33 hors préparation. Le [résultat](resultat.json) ne signale ni cause répétée entre cycles ni budget épuisé ni dépendance externe imposant une pause. La reprise de 002 est consommée pour ce cycle.

## Valeur et réalisation

La [story](../../story.md) vise deux résultats fiables, celui de la branche combinée à sa cible exacte avant fusion et celui du SHA intégré à master. Le clone isolé synchronise les références autorisées. Le scan oriente les demandes vers iacockpit-branches ou iacockpit-master. L’hôte autorise la demande et le contrôleur vérifie son identité avant allocation. Un verrou par branche et un marqueur d’admission rattachent une relance au bon build. Une coupure avant le marqueur peut laisser le statut indéterminé. Aucun contrat applicatif Java, React, OpenAPI ou PostgreSQL modifié.

Sur les quatre tâches du [plan](plan.json), seule [001](task-001.md) est terminée après reprise sur les suffixes de noms de branches. [002](task-002.md) reste ouverte après correction vérifiée de l’attribution d’une double soumission. Le contrôle du délai après perte d’agent échoue. 003 et 004 reportées par dépendance.

## Vérification

L’[audit indépendant](../../validation/2026-12-28-1628-9a7b13e/index.md) porte sur le diff local de story/070, base et HEAD 9a7b13e6b45c4e80c31c3ef6788a1855d1164934. Les 19 empreintes CI concordent, dont ci/sync.py et ci/test_sync.py non suivis à préserver.

| Preuve | Résultat et portée |
|---|---|
| Nouvelle exécution, services CI et déploiement simulé | 115/115 en 69,745 s, build/070/v701/execUnits.txt |
| Nouvelle sonde Git synthétique, soumission Jenkins simulée | 4 écarts sur 12 décisions, deux refus de master courant et deux acceptations de branches périmées avant scan. Durée inconnue, build/070/v701/execTips.txt |
| Suite synchronisation, CI et cluster réutilisée sur empreintes identiques | 53/54 en 292,608 s, build/070/002b/full.log. Relance calculée à 14 684 ms pour une fenêtre de 15 000 à moins de 25 000 ms. Origine de l’écart inconnue |
| Reprises ciblées | Synchronisation puis 36 tests du moniteur réussis. Relecture de 47 tests incluant moniteur et synchronisation. Suites non cumulables |
| États antérieurs | 001 à 46/46, première version de 002 à 53/53 en 285,280 s et 115/115 en 83,034 s. Ces résultats ne qualifient pas le candidat actuel |

Git, workflow, syntaxe Python, JSON, YAML et Groovy substitué sous JDK 25 réussissent. Le plan local indique final_ready=false. Contrôles Java, web, contrat, construction et paquet bloqués, comparaison errors-v1 indisponible. Aucun Jenkins isolé actif pour la visite UI et aucun paquet exact pour les 48 cas navigateur et 15 audits d’accessibilité. Inspection IDE facultative non exécutée.

Pic de deux exécutions sur métadonnées, séparation des relances à fiabiliser après panne. Aucun résidu sur huit projets jetables. Isolation des paquets, traçabilité, fraîcheur, diagnostics expurgés, budgets et restauration de TEST à prouver. Auteurs et relecteurs distincts, aucun dépassement de mandat établi. Isolation effective des agents et coûts non vérifiables. Protocole de la sonde Git décrit sans son texte intégral.

## Corrections et limites

Huit fiches P1. Trois tâches existantes enrichies, aucune créée. Réalisation par story_realisation.

| Ordre | Travail obligatoire | Relecture |
|---|---|---|
| [002](../../story/task-002-done.md), seule disponible | B01 et B02. Mesurer sortie réelle et réservation avec la même horloge, conserver les seuils et afficher le motif précis dans Jenkins | qa_robustesse |
| [003](../../story/task-003-done.md), après 002 | B03 et B04. Accepter master sans autociblage et refuser immédiatement une cible périmée. B05 et M01 à confirmer en testant le mode qualifiant sans reçu et le nettoyage TEST après panne | qa_securite |
| [004](../../story/task-004-done.md), après 003 | B06 et B07. Qualifier les deux jobs et leurs paquets exacts, vérifier parcours et budgets puis aligner les guides | qa_execution |

La mutualisation des lectures Git peut attendre. Avant migration, rapprocher la file pour éviter les anciens builds sans marqueur au statut indéterminé. Bascule permanente hors périmètre. Aucune documentation fonctionnelle publiée sur ce NO GO. Aucun commit, envoi ni déploiement.

## Choix demandé

Autoriser le cycle 002 sur cette base ou mettre la story en pause ? La reprise proposée commence par 002 avec une mesure dans la fenêtre requise et un motif Jenkins précis. La validation finale devra aussi confirmer les 12 décisions Git et qualifier les deux paquets sans dégrader TEST.
