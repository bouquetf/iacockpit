# Tâche #003 — Story #027 — Exiger les contrôles du paquet et la décision complète

## Objectif
Qualifier le paquet exact et rendre une décision locale reproductible sur les preuves du même build.

## Contexte
- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-005 NFR-E-006 NFR-E-007 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-S-007 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011 NFR-W-001 NFR-W-002 NFR-W-003 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008 NFR-W-009
- Constats : B03 B04 B05
- P0 [B03](../validation/2026-12-26-1041-97325e7/B03.md) et [B04](../validation/2026-12-26-1041-97325e7/B04.md) indépendants, puis [B05](../validation/2026-12-26-1041-97325e7/B05.md) P0 après les deux.
- R01, B06 et R02 sont résolus selon l’audit 003. Conserver leurs contrôles de non-régression.
- Le [plan du cycle 008](../cycles/008/plan.json) reste figé. La [qualification du cycle 008](../cycles/008/task-003.md) reste suspendue. Le [plan 009](../cycles/009/plan.json) reste figé et la [qualification 009](../cycles/009/task-003.md) suspendue. Conserver le [plan 010](../cycles/010/plan.json) et la [suspension 010](../cycles/010/task-003.md). Préserver le [plan 011](../cycles/011/plan.json) et la [suspension 011](../cycles/011/task-003.md). Aucun nouveau cycle automatique.
- Base 97325e7 et travail local. Vérifier la révision et le mandat avant exécution.
- Relecteur : qa_nonfunctional
- Dépend de : Tâche #002, Tâche #004, Tâche #009
- Responsable : story_realisation
- Lire [story](../story.md), [conception](../conception.md), [qualité](../qualite.md) et [protocole](../non-fonctionnel.md). Appliquer C1 à C7 et N1 à N4.
- Respecter AGENTS.md et CONTRIBUTING.md, JDK 25, anglais pour code, commentaires, tests et commits. Aucun commit ni publication.

## Prompt
**NO GO maintenu. Aucune relance automatique.** Le [bilan 011](../cycles/011/bilan.md) suspendait [D01](../validation/2026-12-26-1041-97325e7/D01.md). La tâche 004 est depuis marquée terminée. Pour le nouveau cycle, D01 (export IDE) devient recommandé. Ne pas attendre sa réception. Rapprocher les quatre comparaisons requises du candidat stabilisé. Ne pas rouvrir 004 sur le seul ancien audit.

Après vérification des habilitations et de l’isolement, attendre le mandat explicite de reprise. La reprise automatique est consommée. Seul le coordinateur lance Docker et le navigateur sur installation jetable privée, sans port applicatif publié ni déploiement, avec données synthétiques et images CI_RUNNER_IMAGE et CI_BROWSER_IMAGE approuvées hors candidat. Suspendre si un prérequis manque ou si la fenêtre de revue expire. La sonde conserve Jenkins et les archives pendant la revue, pas une application interactive.

Le [protocole actif](../non-fonctionnel.md#portée-de-la-revue-ui) précise la portée de B03 et B05 pour la prochaine validation. Les anciens audits et la procédure manuelle du cycle 003 restent historiques. Conserver les tests de régression existants sans dupliquer les campagnes des cycles précédents.

### Fichiers concernés
Périmètre de vérification uniquement, sans correction produit ni modification des tests.

Conserver les six étapes et les contrôles #056. Relier chaque résultat au paquet, au build et aux passages vérifiés.

| Fichier | Action | Description |
|---|---|---|
| web/tests/e2e/project-errors.test.ts, ci/runner/browser.config.cjs | Vérifier | Trois refus à exécuter séparément du profil du paquet |
| web/src/index.css:64–66, web/src/components/ProjectEditor.tsx:116 | Vérifier | Contraste de Save Project dès sa réactivation sur le paquet |
| web/src/App.tsx:9–13,27 | Lire | Changement de projet pendant une requête |
| ci/snapshot.py, tools/diagnostics.py, tools/inspection_equivalence.py | Lire | Distinguer les révisions testées du mode linéaire |
| ci/runner/browser.py, ci/runner/release.test.ts, ci/review.py, ci/promotion.py | Vérifier | Parcours, comparaison et décision locale |
| ci/evidence.py, ci/broker.py, ci/registry.py, ci/qualify_probe.py, ci/qualification_metrics.py | Caractériser | Motifs publics, migration et relecture |
| ci/test_build.py, ci/test_broker.py, ci/test_runner.py, ci/test_ci.py | Vérifier | Refus et témoins positifs |

### Signatures / Structures
Conserver les six étapes STAGES, préserver stage_definition(name, client=None) et les consommateurs ensemble. Résoudre chaque chemin depuis le passage sélectionné par verified_passes(folder, row, *, recover=False, agent=None). Préserver summary(folder, row, width) et séparer la décision decision(registry, row, approved) de la consultation. Associer critère, commande, résultat, versions, durée, empreinte, tentative, pipeline, build, parents et SHA testé.

### Tests à implémenter
1. **B03 — paquet exact.** Exiger sur le réseau isolé la suite Playwright et axe de N3, tous les parcours réussis et aucune nouvelle violation. Vérifier la correspondance du paquet, des rapports et des empreintes, les refus en cas de substitution ou d’absence, les traces expurgées après échec et le rapport corrigé. Analyser chaque résultat axe incomplet du build. Les [résultats locaux 011](../cycles/011/task-010.md) ne qualifient pas le paquet.
2. **Complément ciblé B03.** Sur les mêmes octets, couvrir les trois cas exclus du profil de qualification dans `project-errors.test.ts` (premier 503 différé, 412 suivi d’un GET 200 ou 503). Au clavier et au pointeur vérifier un seul PATCH, brouillon et révision conservés, alerte accessible, focus visible sur Save Project dès le refus sauf déplacement volontaire, puis Edit Project après succès. Vérifier Tab et Maj+Tab, absence de fuite entre projets lors d’une réponse tardive, et [contraste](../cycles/010/contraste.md) de 4,5 pour 1 dès la réactivation sur ordinateur. Le complément à 320 px est recommandé. Examiner le champ description en erreur si le doute sur le contraste persiste. Utiliser les traces et mesures du build avant de demander une manipulation supplémentaire.
3. **B04 — combinaison.** Sans hook ni SonarQube, vérifier verifyModules, GatewayBoundaryTest et les quatre comparaisons #056 (javac, Checkstyle, TypeScript, ESLint) selon `errors-v1`. Dans la fenêtre privée, utiliser les valeurs de la sonde pour `python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --requirements $attempt`. Rapprocher les inventaires et occurrences des originaux de la cible et du SHA testé, ou de leur équivalence indépendante. Une combinaison divergente exige ses propres exports, distincts de D01 et de la source. Vérifier quatre refus séparés (cycle, dépendance interdite, accès direct, nouvelle erreur), la publication sans refus d’une alerte faible ou aggravée restant un avertissement et l’acceptation d’un déplacement seul. Exiger BLOCKED pour toute preuve obligatoire partielle, incomparable, périmée ou d’une autre révision.
4. **B05 — après B03 et B04 sur le même build terminal.** Vérifier les droits sur le registre et les revues, l’isolement des runners, applications et navigateurs, les contrôles N1 et les limites de concurrence N4, les durées cumulées, l’interruption, le rejeu et le nettoyage. Vérifier la lecture après échec puis correction sans secret ni marqueur. Les deux largeurs sont recommandées. Rapprocher automatiquement les originaux, mesures et contrôles applicables selon la [procédure CI](../../../../ci/README.md#revue-indépendante). Obtenir par canal de confiance distinct, éventuellement automatisé, le SHA-256 approuvé du fichier de revue complet, distinct de celui de l’équivalence IDE. Recontrôler les pointes et attendre Promotion PASS (0) avec `python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --promotion --review-sha256 $approvedDigest $attempt`. Distinguer FAIL (1) et BLOCKED (2). Vérifier sur copies les refus sans empreinte de confiance, après déplacement de référence, permutation entre deux builds verts et substitution du rapport ou du paquet même avec condensat recalculé.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, sur mandat, lancer une fois les suites ci-dessous en série. Les tests de R01, B06 et R02 y sont inclus. Définir $revision au SHA complet de la copie stabilisée incluant les corrections et le recadrage. Distinguer la base historique, les parents et le SHA réellement testé.

```powershell
python -B tools/workflow.py
python -B -m unittest ci.test_build ci.test_broker ci.test_ci ci.test_runner ci.test_python_checks ci.test_cluster
python -B -m ci.qualify_probe $revision --copies 1
python -B -m ci.qualify_probe $revision --boundaries
python -B -m ci.qualify_probe $revision --concurrency --review-seconds 1800
```

Exiger code 0, aucun test désactivé, les refus attendus et les preuves N1 à N4 du [protocole](../non-fonctionnel.md). Les sondes seules ne prouvent ni le quatrième refus B04 ni le PASS authentifié. Conserver les rapports expurgés avant fermeture.

### Documentation
Transmettre à story-docs la distinction entre queueMs et queueToAgentMs depuis l’accusé local jusqu’au démarrage du build et de l’agent respectivement, les limites de lecture, commandes, équivalences et refus à documenter dans ci/README.md et docs/guides/workflow.md lors de la livraison. Renommage en task-003-done.md réservé au coordinateur après tests verts et revue indépendante.
