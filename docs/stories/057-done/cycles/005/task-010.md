# Contrôles Python — 010

Sur b059660, mission a10, revue r10, le 24 décembre. Le conteneur Python 3.13.7 est isolé avant toute création du réseau applicatif. La révision précédente de l’image, Bookworm, a échoué sur 24 tests avec Git 2.39.5. Trixie avec Git 2.47.3 passe les 45 tests outils et 16 tests du cycle, puis les 3 et 12 historiques de bf0c614. Preuve locale build/057/c5/real1.log. Aucun réemploi de cache local.

Reprise ciblée sur perte du diagnostic en cas d’échec Python puis panne du runner. Le courtier interrompt la préparation avant le réseau avec compteurs et identifiants. Avis r10 favorable après reprise. python -B -m unittest ci.test_python_checks ci.test_broker, 42 tests réussis en 5,500 s. git diff --check ci réussi. Fichiers ci/isolation.py, evidence.py, python_checks.py, test_python_checks.py, test_broker.py et README.md. Aucune intervention sur le service partagé. La preuve du build complet relève de 003.
