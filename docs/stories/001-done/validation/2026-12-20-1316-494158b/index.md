# Story 001 - NO GO

Audit UI du 20 décembre 2026 à 13 h 16, master, HEAD 494158bbca867727b8e539cac36f518aaf73cdf3 comparé à tout le travail local. [Story](../../story.md) · [Audit précédent](../2026-12-20-1110-494158b/index.md) · [Cycle](../../cycles/001/suivi.md).

Les lectures ne passent pas toutes par la passerelle imposée par la spécification (§ exigences, ligne 104) et la tâche 003. Ce seul écart bloque le critère 4. La resélection d’une action actualisée présente également un risque d’écrasement à vérifier en priorité.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [B04](B04.md) | P0 | à corriger | fix_droits | Aucun | Soumettre les lectures à la passerelle |
| [B05](B05.md) | P0 | à confirmer | fix_interface | Aucun | Conserver la révision du brouillon lors d’une resélection |
| [M11](M11.md) | P1 | à corriger | fix_interface | [B05](B05.md) | Prévenir la perte de saisie dans la fiche d’action |
| [M12](M12.md) | P1 | à confirmer | fix_backend | [B04](B04.md) | Signaler les conflits d’écritures simultanées |
| [M13](M13.md) | P1 | à confirmer | fix_backend | [B04](B04.md) | Valider les entrées avant persistance |
| [M14](M14.md) | P1 | à corriger | fix_backend | [B04](B04.md) | Éviter le cumul des rôles principal et secondaire |
| [M15](M15.md) | P2 | à confirmer | fix_outillage | Aucun | Qualifier les dépendances signalées par npm |

## Périmètre et méthode

Avant publication, git status --short --untracked-files=all donne 248 entrées dont 213 non suivies. git diff --cached montre 31 ajouts. git diff montre 14 écarts, dont cinq suppressions de chemins ajoutés à l’index. Même décompte après les commandes. Inclure les sources, migrations, client généré, guide et tests non suivis dans la revue de livraison. Séparer les réglages IDE et l’outillage des agents. HEAD seul ne contenait ni src ni web. Le build compile React puis copie dist dans Quarkus. Le navigateur utilise le client généré et les ressources REST. Aucun changement de code, test, référence visuelle ou index Git pendant cet audit.

Deux contextes sans historique pour qa_perimetre et qa_metier, réutilisés pour régression, architecture et performance d’une part, robustesse et sécurité d’autre part. Navigation, accessibilité, couverture, exécution, statique et synthèse traitées dans le contexte d’audit. Planification confiée au premier contexte réutilisé. Pas d’agent de correction.

## Matrice et rapprochement avec le cycle 001

| Critère et risque | Contrôle, résultat attendu et observé |
|---|---|
| 1. Saisie et modification dans le bon projet | workflow.test.ts, changement Alpha/Beta et renommage après rechargement réussis. B01 et B03 résolus. M11 concerne un autre cas dans la même fiche. |
| 2. Identité stable et indépendance de la planification | UUID et état IN_PROGRESS retrouvés après rechargement. ActionStateTest et ActionResourceTest vérifient transitions et planification. Pas de couverture exhaustive de toutes les combinaisons. |
| 3. Action unique dans plusieurs contextes | Même UUID, une occurrence par contexte après liaison. ActionResourceTest vérifie aussi le retrait. M06 résolu pour la lecture par projet, deux instructions SQL pour 1, 10 et 100 liens selon le cycle 014 et test projectActionReadsStayBounded au vert. Promotion inverse en défaut M14. |
| 4. Passerelle, droits et audit | Échec B04 sur les GET. Les tests de rejeu avec droits révoqués, d’ancienne clé et auditOnlyCommittedActionChanges valident les corrections M01 et M10 sur les commandes. |
| 5. Rejeu, absence de doublon et conflits | B02 et M03 résolus sur les scénarios couverts. ProjectResourceTest et ActionResourceTest vérifient les rejouages et la divergence. Les traces de deux sessions confirment 412 puis reprise 200. Restent B05, M12 et M13. |
| 6. Confirmation et échec | ActionForm et components sous Vitest attendent l’API avant confirmation. M02 résolu pour le 412 vide suivi d’un GET, brouillon conservé et reprise volontaire. M11 limite la conservation des champs hors conflit. |
| Guide et contrat | M07 résolu par actionResponseContracts et action-contract.test.ts. Les 31 fichiers du client ont été comparés sur copie isolée lors de la tâche 015. Pas de régénération ici. La commande verify:api utilise git diff et ne prouverait pas la conformité de fichiers non suivis. |

La preuve antérieure [après redémarrage](../../../../../build/validation/loop008-links-restart.txt) indique cinq comparaisons positives, créations projet et action 201, PATCH 200, ajout et retrait 204, ETag successifs 0, 0, 1, 3 et 4. Divergence 409, valeur courante préservée, trois CREATE, deux UPDATE, un LINK_ADDED et un LINK_REMOVED. Ce redémarrage du cycle 008 n’a pas été répété. Les clés historiques sans acteur restent réservées.

## Parcours Chromium

[Rapport HTML](../../../../../build/validation/iac-ui-cc7c2e5d6c1f/html/index.html) · [Résultats et pièces jointes](../../../../../build/validation/iac-ui-cc7c2e5d6c1f/results.json) · [16 traces](../../../../../build/validation/iac-ui-cc7c2e5d6c1f/artifacts/)

| Écran, dimensions et saisie | Étapes et observation par rapport à l’attendu |
|---|---|
| Liste vide simulée, 320×800, 390×844, 768×1024, 1440×900 | Quatre comparaisons conformes. Test séparé de l’icône au premier chargement et après rechargement, HTTP 200 image, M08 résolu. |
| Liste et fiche, 1280×720, clavier et pointeur | Création au clavier, Tab et Entrée jusqu’à la sélection, aria-current actif. Renommage par clavier, nom, état et UUID persistants. Au pointeur, deux projets, deux actions, édition puis liaison et rechargement conformes sur PostgreSQL. La sélection est refaite après actualisation. |
| Édition Alpha puis Beta, 390×844, clavier et pointeur | Annulation puis abandon explicite. Quatre créations 201 par scénario et aucun PATCH parasite dans les traces. |
| Édition concurrente, 1280×720, pointeur | Enregistrer Remote puis le brouillon dans l’autre session. Un PATCH 412 et deux 200 au total, dont celui de la reprise. La resélection B05 n’est pas testée. |
| Liaison, 320×800, Tab, Maj+Tab, flèches et Entrée | Liste filtrée simulée, ressources réelles. Annulation puis retour au déclencheur, refus 403 simulé avec focus sur l’alerte, nouvel essai 204 réel, focus visible sur le titre puis le champ. M04 résolu. |
| Action liée, 320, 390, 768 et 1440×900 | Données enregistrées et liste filtrée simulée. À 100 et 200 % de texte CSS, aucune coupure mesurée et Edit accessible au pointeur. M05 résolu sur cette simulation. |

Six pièces axe vérifiées, liste vide à deux largeurs, détail, liaison, refus et liaison réussie. Zéro violation et aucun contrôle incomplet. Les scénarios B05 et M11 sont issus de la lecture du code, sans démonstration Chromium dédiée. Pas de cible isolée restante après nettoyage pour une exploration supplémentaire. Restent à examiner au lecteur d’écran les annonces et au zoom natif le rendu. Aucune certification WCAG.

## Commandes depuis la racine

| Commande | Code | Résultat |
|---|---|---|
| .\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest' | 0 | Deux classes ciblées, 9 et 6 tests dans le rapport complet. |
| .\gradlew.bat build | 0 | [27 tests Java](../../../../../build/reports/tests/test/index.html), 10 XML, aucune erreur, omission ou défaillance. PostgreSQL Dev Services isolé. buildWeb exécuté, 6 tâches exécutées et 10 à jour. |
| powershell.exe -NoProfile -File web/scripts/validate-ui.ps1 | 0 | Exécution unique Docker Compose, 16 réussites en 13,2 s, aucune omission ni instabilité. Pile supprimée. |
| npm.cmd --prefix web test | 0 | 12 tests dans quatre fichiers. |
| npm.cmd --prefix web run check | 0 | TypeScript sans émission. |
| npm.cmd --prefix web run lint | 0 | ESLint sans avertissement, M09 résolu. |

Le [rapport npm du cycle 013](../../../../../build/validation/audit013.json) correspond à une commande antérieure de code 1. Trois paquets critiques (Vite, Vitest, Tinypool), un élevé (React Router), trois modérés. Aucun import de react-router dans web/src. Vite compile dist et Vitest tourne sans UI pendant ces commandes. Les conditions d’exposition des outils de développement restent à qualifier avec M15. Ce rapport ne prouve aucune compromission de l’application livrée.

Les artefacts build sont temporaires. Pas de test sur la base de développement ni de migration sur une ancienne base réelle. Surveiller les refus en lecture, conflits 409/412, réponses 500, audits en double, latence et nombre de lectures de projets par mutation. Les listes ne sont pas paginées et les contrôles d’écriture parcourent les projets liés. Le contrôle SQL de M06 ne mesure pas ce coût. Distinguer une nouvelle tentative manuelle avec une nouvelle clé du rejeu serveur d’une même clé.

## Plan de correction

Sept tâches nouvelles, aucun réemploi et aucune réouverture de tâche terminée. Les lectures B04 sont distinctes du rejeu M01. B05 porte sur la resélection avant toute erreur serveur, en complément de M02. Pour les risques à confirmer, commencer par une mesure ou un test de caractérisation. Les tâches ne sont pas exécutées pendant l’audit.

| Constat | Tâche | Prérequis du nouveau lot |
|---|---|---|
| B04 | 017 | Aucun |
| B05 | 018 | Aucun |
| M11 | 019 | 018 pour stabiliser le même éditeur |
| M12 | 020 | 017 pour vérifier le conflit avec lectures autorisées |
| M13 | 021 | 017 pour isoler les erreurs de saisie des refus d’accès |
| M14 | 022 | 017 pour garantir la visibilité des projets contrôlés |
| M15 | 023 | Aucun |

Commencer par 017. Les choix de correction de M14 et d’évolution des dépendances de M15 nécessitent une revue sur les résultats obtenus.

## Reprise ciblée

```text
$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/2026-12-20-1316-494158b/B04.md
```

