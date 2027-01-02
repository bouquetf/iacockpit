# Reçu 008 — manifeste de restauration

a8 fix_backend de 02h38m51 à 02h42m24 environ. B05 reproduit avec python -B -m unittest discover -s tools -p test_recovery_contracts.py. Premier lancement bloqué par les permissions Windows en 417 ms, huit répertoires temporaires synthétiques potentiellement résiduels hors dépôt, sans inventaire ni nettoyage incertain. Relance autorisée, code 1, 2 258 ms dont 1 790 ms de tests. 11/12, huit faux succès dans une méthode.

Seuls tools/recovery_store.py et tools/recovery_postgres.py changent en production. Lecture stricte des métadonnées, pièces, catalogue puis schéma et instantané avant fresh. Format 1 et signatures inchangés. Dans tools/test_recovery_contracts.py, huit cas conservés avec empreinte recalculée, omissions récursives, copie, témoin et référence inchangés, appels de création contrôlés. Les écarts de contenu bien formés restent détectés après création. Succès Compose et promotion après redémarrage. Dans tools/test_recovery.py, doubles nominaux complétés. r28 écartée, 14/14 mais 4 erreurs sur 2 méthodes de CreationTests en 20 068 ms, instantané vide complété par a8 avant examen du diff. Aucun avis ni résultat de r28 utilisé pour clôturer.

R4 et S4, sortie 1 sans réussite ni marqueur privé pour les huit types et les omissions, aucune création de volume ni de conteneur. R5 et Q9, témoins, interruption et assertions antérieures préservés. L’empreinte seule ne prouve pas la provenance. Limites Docker tardif, chiffrement et port inchangées.
r8 qa_robustesse et i8 qa_increment de 02h41m53 à 02h44 environ, avis favorables indépendants sur r29 uniquement. Aucun écrit produit. 63 tests sans omission et compilation verte. Rapprochement NFR manuel, ancien format. SOLID, KISS et YAGNI satisfaisants. Risque DRY facultatif de divergence de la liste des exclusions entre capture et lecture.

Base a9f96ce, candidat ce88e88674aa32a18b96c9e389dd78742e6e8dc62321c58418025a1abcc84e4e. Rapports dans build/iac064/c4/ce88e88674aa32a18b96c9e389dd78742e6e8dc62321c58418025a1abcc84e4e/. Horaires locaux dans suivi.md. CPython 3.13.7, JDK 25. Aucun Docker, service, changement HTTP ou publication. Contrôles sur données synthétiques, distincts de la finale.

- python -B -m unittest discover -s tools -p test_recovery_contracts.py (code 0, 4778 ms) Ran 14 tests in 4.279s
- python -B -m unittest discover -s tools -p test_recovery.py (code 0, 22687 ms) Ran 33 tests in 22.332s
- python -B -m unittest discover -s tools -p test_deploy_local.py (code 0, 796 ms) Ran 16 tests in 0.496s
- python -B tools/workflow.py --story 064 (code 0, 306 ms)
- python -B -W error -c from pathlib import Path; [compile(p.read_bytes(), str(p), 'exec') for p in Path('tools').glob('*.py') if 'recovery' in p.name or 'deploy_local' in p.name] (code 0, 115 ms)

NFR-S-004, diagnostic corrélé sans marqueur privé. NFR-R-004, refus explicite et copie inchangée. NFR-R-005, restauration après redémarrage et interruption de B vérifiées sur doubles. NFR-Q-009, huit échecs reproduits puis régression couverte par ManifestTests et omissions. Résultats conformes aux attentes de la matrice pour cet incrément. Recette réelle réservée au coordinateur.

Clôture sans modification du contenu vers task-008-done.md.
