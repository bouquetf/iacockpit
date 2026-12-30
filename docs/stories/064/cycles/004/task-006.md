# Reçu 006 — revalidation des contrats et incidents Docker

a6 story_realisation, 02h44 à 02h45 environ. Aucun changement de fichier. Tests existants de 003 complétés en 008. Après les huit faux succès de 003, relance sur doubles avec autorisation pour les ACL Windows. Les deux commandes unittest du prompt (contrats et récupération ci-dessous) donnent respectivement 14/14 en 3,335 s et 33/33 en 22,502 s de tests, codes 0.

Les contrats couvrent les manifestes et reçus, les refus sans fuite, les pertes de réponse, une création tardive, l’indisponibilité et le nettoyage ciblé. Trois substitutions descriptives et les omissions exigent le préfixe et un message non vide, sans imposer de libellé complet. Le test de création tardive caractérise la limite existante, sans en changer le traitement.
r6 story_relecture et i6 qa_increment, 02h45m40 à 02h47 environ. Avis indépendants favorables, 63 succès sans omission et compilation verte, rapprochement NFR manuel. Douze méthodes préservées, deux ajoutées en 008. Classes des reçus et incidents inchangées. Reçus émis sur quatre parcours, sans relecture par le produit. SOLID, DRY, KISS, YAGNI et anglais vérifiés.

Base a9f96ce, candidat bca0c81b7ba589b269990329e15a63688aae6721818db0ee46901c034dbf1f3d. Rapports dans build/iac064/c4/bca0c81b7ba589b269990329e15a63688aae6721818db0ee46901c034dbf1f3d/. Horaires locaux dans suivi.md. CPython 3.13.7, JDK 25. Aucun Docker, service, changement HTTP ou publication. Contrôles sur données synthétiques, distincts de la finale.

- python -B -m unittest discover -s tools -p test_recovery_contracts.py (code 0, 3578 ms) Ran 14 tests in 3.254s
- python -B -m unittest discover -s tools -p test_recovery.py (code 0, 22438 ms) Ran 33 tests in 22.116s
- python -B -m unittest discover -s tools -p test_deploy_local.py (code 0, 590 ms) Ran 16 tests in 0.313s
- python -B tools/workflow.py --story 064 (code 0, 297 ms)
- python -B -W error -c from pathlib import Path; [compile(p.read_bytes(), str(p), 'exec') for p in Path('tools').glob('*.py') if 'recovery' in p.name or 'deploy_local' in p.name] (code 0, 93 ms)

NFR-S-004, diagnostic corrélé sans marqueur privé. NFR-R-004, refus explicite et copie inchangée. NFR-R-005, restauration après redémarrage et interruption de B vérifiées sur doubles. NFR-Q-009, huit échecs reproduits puis régression couverte par ManifestTests et omissions. Résultats conformes aux attentes de la matrice pour cet incrément. Recette réelle réservée au coordinateur.

Clôture sans modification du contenu vers task-006-done.md.
