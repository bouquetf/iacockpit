# Tâche 002 du cycle 002

L’auteur `story_realisation` (a2) a reproduit [B01](../../validation/20270102-121245-4406f0e/B01.md).
Il a séparé la validation IAFlow des lectures Git. Après Git, la demande
de jeton et la remise à l’agent relisent la session, vérifient la preuve,
la règle et la réservation ouverte. Même format de preuve et mêmes signatures.
Le lanceur reste inchangé. Aucune nouvelle dépendance.

## Vérifications du 2 janvier 2027

Depuis la racine du worktree, Python 3.13.7, JDK 25. Les tests avec
répertoires temporaires utilisent l’hôte après le refus Windows 5 dans le bac à sable.

```powershell
$env:PYTHONPATH=(Resolve-Path tools).Path
python -B -m unittest tools.test_resume_story.ResumeTests.test_claim_withholds_token_when_session_changes_during_git tools.test_resume_worker.LocalIntegrationTests.test_dependency_handoff_rechecks_session_after_git_over_two_passes
python -B -m unittest tools.test_resume_story tools.test_resume_worker tools.test_workflow
python -B tools/workflow.py --story 080
python -B tools/workflow.py --missions docs/stories/080/cycles/002/missions.json
git diff --check
```

Les deux nouveaux tests passent du code 1 avec 17 sous-cas en échec au
code 0. La sélection des 43 tests passe sur l’hôte en 1,334 s chez l’auteur,
1,325 s chez le parent après gel, code 0. Elle comprend 23 tests de
réservation, 12 du lanceur et 8 du workflow. Les contrôles de plan,
de missions et du diff suivi passent avec le code 0. Compilation en mémoire
des quatre fichiers par le parent avec avertissements traités en erreurs,
code 0. Synchronisation du plan local à la révision 5 après gel des tests.
Pas de suite applicative, d’inspection IDE ni de publication.

| Exigence | Attendu et preuve observée |
|---|---|
| NFR-S-001 | Refuser une décision tardive. La sonde de remise passe de 1 à 2 lectures IAFlow pour 4 commandes Git. Aucun jeton remis si la décision arrive pendant la vérification de la réservation. |
| NFR-C-007 | Rejeter une preuve périmée. Sur deux passages, chacune des huit dérives passe de 1 appel et 1 clôture à 0 et 0, avec réservation persistante. Le témoin stable conserve 1 appel et 1 clôture. Les lectures IAFlow passent de 4 à 6 pour 16 commandes Git. |
| NFR-Q-009 | Tester la régression sur décision, arrêt, session, cycle, révision, attente, séquence et échec de relecture. Les deux tests ciblés couvrent ces huit cas. Les contrôles de révocation et de changement de master restent actifs. |

Le parent a aussi exécuté par `python -B -` une sonde dans deux dépôts
jetables avec IAFlow réel et SQLite. Introduire une question synthétique
à l’entrée de la lecture de dépendance simulée, après création du schéma
de sortie du lanceur. Sur deux passages, avant correction, un appel du
double et une finalisation. Après correction, zéro appel, zéro finalisation,
puis `reserved` et `reconciliation_required`. Mesures terminées avec le code 0.
Un ancien témoin externe devenu `idle` a été refusé (assertion de remise
en échec, code 1). Sur un dépôt neuf avec événement causal et session active,
une remise simulée en deux passages, code 0. Aucun signal sur le dépôt réel.

| Fichier sous tools | SHA-256 |
|---|---|
| resume_story.py | `1a7d762eb362959619b517f87af9aade5314d37b0dede0e79fdb3124cde7f330` |
| resume_worker.py (inchangé) | `5c088ba7f765610ee77eb47f8f8de903c11bf78c8f39f69c1c15123e2949ff5c` |
| test_resume_story.py | `bb0858ca96fa240366c71c0853bc838b7fa09eda705198d0979ff8e214cf8938` |
| test_resume_worker.py | `c3828591e9d8491f651390ab67690fd6055c66ea9a917e716eda2ee3f119720a` |

Les observations Git et IAFlow restent distinctes. Si la remise est
incertaine, rapprocher la réservation des preuves avant toute nouvelle
initiative. Les durées individuelles des missions et leurs coûts sont inconnus.

## Relectures indépendantes sur les quatre empreintes

- Avis favorable de `qa_securite` (s2). CA2, CA4 et les trois exigences
  attribuées sont couverts. La logique commune évite la duplication et
  conserve les contrats existants. Piste facultative pour renforcer le
  test de confidentialité du premier statut en cas d’erreur.
- Avis favorable de `qa_increment` (i2). Sonde avec SQLite en mémoire,
  57 scénarios sur deux passages. 56 dérives pendant les quatre commandes
  Git à la réservation ou à la remise, zéro appel, zéro clôture et réservation
  conservée. Le témoin stable donne un appel et une clôture.
- Aucune substitution de profil. Fin de la tâche par le parent après
  vérification de l’empreinte prévue et de la disponibilité de la destination
  [task-002-done.md](../../story/task-002-done.md). Aucun exemple HTTP.
