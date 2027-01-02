# Tâche 001 - Réservation et reprise

Base `4406f0edffcd`. L’auteur m4 a créé `tools/resume_story.py` et
`tools/test_resume_story.py`. Le coordinateur a pris le rôle m8 pour le
lanceur et son test dans `tools/resume_worker.py` et `tools/test_resume_worker.py`.
Les lectures m5, m6 et m9 ont signalé une remise limitée au numéro de story,
une réponse contradictoire acceptée et un arrêt au statut incertain. La
correction m11 et le raccordement m8 transmettent la portée après vérification,
refusent les doublons et conservent les réservations. Relectures m12 et m9
sans défaut bloquant. La cadence séquentielle est précisée dans le guide.

## Vérifications

- Python 3.13.7, `$env:PYTHONPATH=(Resolve-Path tools).Path` puis
  `python -B -m unittest tools.test_resume_story tools.test_resume_worker tools.test_workflow`.
  Code 0 sur 41 tests en 1,181 s. Les 22, 26, 30 et 39 tests intermédiaires
  recoupent cette sélection. Le bac à sable Windows refuse l’accès aux dossiers
  temporaires, les suites synthétiques ont été exécutées sur l’hôte.
- S1, S2, S4, S6, C6 et C7. Vérification du périmètre et des décisions avant
  remise, marqueur privé absent des sorties, registre local et preuve liée.
  Les tests de dérive, décision, expiration de commande et concurrence sont passés.
- R1 à R5. Deux processus, arrêt, révocation, reprise avec base vierge ou
  endommagée, et refus de la seconde remise après redémarrage vérifiés.
- Q1, Q6, Q9 et W1. Modules importés, non-régression couverte, logique de
  contrôle partagée par CLI et lanceur, séparation réservation et exécution.
  Pas de nouvelle dépendance. Périmètre Python et guides uniquement.
- Essai sur un dépôt temporaire et IAFlow réel avec agent simulé. Deux passages,
  une seule remise. Sur le poste, la #075 attend son signal et la #079 la
  clôture de la #075. Aucun agent réel lancé pour ces deux stories, aucune
  preuve de qualification Jenkins.

La reprise ne requiert pas de nouvelle conversation après un déblocage
admissible. Le poste doit rester disponible et le processus en cours.

## Chronologie et limites

Le 2 janvier 2027, heure de Paris, m4 a figé ses écritures avant m8.
Après les premières relectures, m11 a figé les siennes avant la reprise
de m8. Horaires précis des auteurs et coûts individuels non mesurés.
Les modifications de code de ces missions sont successives.

Hors des tests, le parent a contrôlé la pointe publiée avec `git ls-remote`
et lancé le coordinateur privé à 12 h 09. Il vérifie GitHub et peut
rafraîchir la référence locale de master par `git fetch` sans changer de
branche. Un futur appel à Codex consomme du quota. Le premier relevé a
laissé les deux dossiers en attente sans création de registre de réservation.
Après le constat de l’audit sur la décision tardive, le parent a déposé
`STOP` à 12 h 12. La mise en service reste suspendue.

| Fichier sous tools | SHA-256 testé |
|---|---|
| resume_story.py | `b9f09990a0c323ec6d398721c2de1e8cfa4b11987d3b22d24a89fec67e56527f` |
| resume_worker.py | `5c088ba7f765610ee77eb47f8f8de903c11bf78c8f39f69c1c15123e2949ff5c` |
| test_resume_story.py | `806815c860118500030f1863b0ab4574e3713781dd871b49b25d5ee463bdacee` |
| test_resume_worker.py | `ed64defe03520b03e125ca1ee3057e275ef97cb0085dcab1606710c685895489` |
