# Story 078 · GO avec réserves

Audit du 2 janvier 2027 sur `story/078-human-decisions`. Base explicite `7eb046a211fc0f2674dcd114ddeaa2eb078c19ea`, HEAD `5b399bbfd67c598d8cba89ddc20a0cc2013ebf21` avec corrections locales et fichiers de story non suivis. Cycle 003, tentative 1, politique `errors-v1`. Réserve facultative sur la couverture IDE.

| Critère | Observation |
|---|---|
| C1 · Continuité | La boucle française et le parcours anglais conservent les exceptions de recette et de suivi pas à pas. Contrôle documentaire sans simulation du dialogue. |
| C2 · Correction bornée | Les empreintes des tâches déjà terminées sont établies au démarrage puis comparées au bilan et à la reprise. Seules les tâches du plan peuvent rejoindre les tâches terminées. Les quatre dérives sont refusées sans créer de plan 002. Un nouveau numéro reste admis, avec reprise à plan identique. Le coordinateur vérifie le sens des corrections. |
| C3 · Compatibilité | Les tests de référence manquante ou incohérente refusent la poursuite. Un ancien plan reste utilisable par accord explicite, sans transmission du mandat. |
| C4 · Livraison | L’orchestrateur et la procédure de livraison conservent les décisions distinctes. Les tests de classement passent. Le changement de cible pendant l’audit impose un rejeu et une qualification distincts. |

Les [13 exigences](../../non-fonctionnel.md) sont reliées au [reçu 003](../../cycles/003/task-003.md). Les 38 tests de boucle, 8 du workflow et 6 de classement ainsi que cinq scénarios Git ont été réutilisés à empreintes identiques. Les suites de livraison de W7 et les contrôles C6 et C7 exigent le futur candidat publié. La tentative `4e4f6526` est historique.

## Passes indépendantes

Trois missions en lecture seule lancées à 11 h 47, heure locale. Aucun fichier modifié. Modèles et coûts non communiqués.

- t783 (qa_trace) a rapproché les trois générations d’inventaire et les empreintes des reçus. En mémoire, il a reproduit la dérive HTTP de 001 sur `f9afd83` corrigée en 002 puis les sept tests de 003 en échec ou erreur sur `5b399bb`. Les 38 tests de boucle passent sur le correctif.
- g783 (qa_governance) confirme le respect de la mission, la séparation des rôles et des écritures et le budget. Le dossier temporaire antérieur inaccessible dans le bac à sable a été confirmé vide et non suivi par le coordinateur.
- v783 (story_validation) a simulé 500 combinaisons sur les prompts et les exemples HTTP avant et après le bilan. Les 10 admissions et 490 refus sont conformes. Aucun plan créé après refus. Les passes de périmètre, métier, conception, régression, robustesse, sécurité, couverture, diagnostics, exécution et synthèse ont partagé ce contexte indépendant de l’auteur et du relecteur. Les trois avis concordent.

## Qualité et limites

La séparation collecte et comparaison, la règle partagée, la comparaison directe et l’absence de dépendance nouvelle confirment les observations SOLID, DRY, KISS et YAGNI du reçu. Compilation Python 3.13.7 sur les trois états sans erreur ni avertissement. Profil TOML valide. Plan, contrôle du workflow et des missions et `git diff --check 7eb046a` réussis. 27 skills, 42 profils et trois tâches terminées. Avis Git sur les fins de ligne. Inspection JetBrains non confirmée. Aucun changement de parcours applicatif ou de charge de service justifiant une recette UI ou une mesure de performance du produit.

Aucune anomalie ouverte, aucune fiche ou tâche supplémentaire. Aucune décision de fusion ou de déploiement.
