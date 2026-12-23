# Tâche 011 — lecture de la pointe Git

Story/025-ci 8661456 et incrément local. 23 h 25 à 23 h 31. Première passe a611, i611, s611 et r611 en contextes distincts, modèles non relevés. Deux échecs avant correction puis 21 MonitorTest réussis (build/validation/a611), deux fichiers modifiés selon mandat. Inspection PyCharm cycle611 sur copie conforme, profil de HEAD et SDK 3.13, 21 chemins. Plus de diagnostic is_dir mais un avertissement faible sur decode ligne 136. Compilation, configuration, 25 tests sans saut en 111,792 s et huit admissions, pic deux, maximum à chaud 1,866 s. Preuves sous build/validation/jenkins-live-inspect/cycle611*. Revue défavorable. Une disparition après localisation et avant stat peut aussi retarder la détection. Reprise unique b611 avec test ciblé et typage.

Reprise b611 de 23 h 31 à 23 h 36. Un échec sur 22 avant correction puis 22 succès de python -m unittest ci.test_ci.MonitorTest -v (build/validation/b611). Cas couverts avant recherche et avant stat, B au premier scan, un seul POST sur deux scans. Une pointe remplacée entre deux scans peut rester invisible. 21 dossiers temporaires sous a611 après refus du bac. Aucun impact fonctionnel côté cockpit.
Sur les 21 empreintes concordantes de cycle611b.json sous build/validation/jenkins-live-inspect, PyCharm 2026.3.2 inspect sur cycle611b-project, profil Project Default de HEAD, SDK Python 3.13, -v2, 21 chemins analysés et aucun diagnostic ci/. Python 3.13.7, Docker Linux 29.9.2, Compose 5.6.1. Commandes du coordinateur, codes 0 sur projets jetables sous Windows.

- python -m compileall -q ci et docker compose -f ci/compose.yaml config -q
- python -m unittest discover -s ci -v, 26 succès sans saut en 134.478 s, expirations ['15603', '15596', '30773'] ms. Voir cycle611b-tests.log
- python -B -m ci measure, huit admissions, pic deux, maximum à chaud 1.876 s sous 60 s. Nettoyage 2.239 s. Voir cycle611b-measure.log et cycle611b-cluster.log.

Avis favorables i611b, r611b et s611b, B05 et Q02 résolus. Liens Markdown des stories hors copie CI à vérifier au dépôt. Clôture task-011-done.md.
