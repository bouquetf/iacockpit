# T?che #010 - Story #025 - R?soudre les diagnostics Python avant inspection finale

## Objectif
Lever le pr?requis technique de la t?che 005 sans changer le contrat Jenkins ni d?sactiver de contr?les.

## Contexte
- [Story #025](../story.md), C1 ? C5, [Q01](../validation/20261222-2133-8661456/Q01.md), conception, qualit? et CI-1 inchang?s.
- Priorit? : P0
- Responsable : story_realisation
- Relecteur : qa_statique
- D?pend de : T?che #009
- N?cessaire pour : T?che #005

## Prompt
Lire AGENTS.md et CONTRIBUTING.md. Code, commentaires, tests et commits en anglais. Reproduire sur la copie inspect?e les diagnostics de build/validation/jenkins-live-inspect/rapport.md. Corriger au plus pr?s des usages. Pr?server la port?e et les assertions des tests, les refus et les codes de retour. Aucun masquage ni changement de profil. Ne jamais viser le cluster permanent.

### Fichiers concern?s
ci/test_ci.py, ci/client.py, ci/measure.py, ci/__main__.py et ci/jenkins/credentials.py uniquement.

### Signatures / Structures
Garder les commandes, les requ?tes Jenkins et les formats ?chang?s. V?rifier les types et les cas absents.

### Tests ? impl?menter
Pr?server les sc?narios existants et couvrir les branches nouvelles si n?cessaire.

### Crit?re de fin - tests verts
Sous Python 3.13, python -m compileall -q ci et python -m unittest discover -s ci -v, codes 0, aucun saut. Nouvelle inspection Project Default sans diagnostic sur ces fichiers et revue ind?pendante.

### Documentation
Signaler les limites au coordinateur, sans publication fonctionnelle.
