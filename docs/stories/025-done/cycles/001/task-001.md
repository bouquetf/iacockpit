# Tâche 001, cycle 001

Base 8661456 le 22 décembre 2026. Auteurs a025001 dès 15 h 58, contrôleurs i025001 dès 16 h 04 et relecteurs r025001 dès 16 h 06 en contextes vierges distincts. Modèle non relevé. Rôles et budgets dans missions.json. Aucun autre produit modifié.

Avant, python -m ci --help échouait (1). Création sous ci/ de .gitignore, README.md, __init__.py, __main__.py, example.json, measure.py, queue_db.py, runner.py, service.py, source.py et test_ci.py. Surveillance de pointes Git locales, historique durable et relance. La sonde Docker traite le format du SHA uniquement. Les pointes intermédiaires entre lectures peuvent être manquées.

Python 3.13.7 et Git 2.45.1. python -m compileall -q ci, python -m unittest discover -s ci -v et python -m ci measure, codes 0. Neuf tests dont expiration accélérée. Contrôle indépendant après autorisation des temporaires Windows et Docker, 9/9 en 5,107 s et 8 sondes sur 8. Maxima des trois séries hors échauffement 1,736 / 1,697 / 1,666 s, pic mesuré sur les intervalles 2, aucun résidu observé. Auteur 1,651 / 1,652 / 1,734 s.

git diff --check code 0. Relecture indépendante et décision à 16:13:09.

Première revue défavorable. Une mauvaise référence interrompait toute la lecture. Reprise ciblée story_realisation2 entre 16 h 08 et 16 h 11 sur source.py, queue_db.py, service.py, __main__.py, test_ci.py, README.md. Deux tests rouges reproduits puis verts. Même séquence de commandes, codes 0. qa_increment2 confirme 13/13 en 6,828 s et 8 sondes réussies, 1,946 s à chaud initialement puis 1,663 / 1,672 / 1,712 s, pic 2, durées 0,275 à 0,369 s. story_relecture2 favorable, PermissionError et ValueError reproduites en mémoire, branche suivante conservée et dédupliquée. Les mesures du README sont une série antérieure.

Clôture locale du prompt en task-001-done.md.
