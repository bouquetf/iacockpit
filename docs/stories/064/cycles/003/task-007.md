# Tâche 007 — clôturée

Base a9f96ce, missions a7 story_realisation, r7 story_relecture, i7 qa_increment, contextes indépendants de 02h09 à 02h15 environ. Modèles et coûts non exposés. Seul ajout de l’auteur, tools/recovery_capture_probe.py FE826994. Coordinateur pour l’exécution et la [note durable](../../limites.md). Rapprochement de la note par r7 sur [mesures.json](mesures.json).

- NFR: NFR-R-004 NFR-R-005 NFR-Q-009 NFR-S-004

Compilation mémoire et revue SOLID DRY KISS YAGNI favorables, anglais vérifié. i7 a exécuté `python -B -m unittest discover -s tools -p test_recovery.py`, 33/33, 15,407 s, code 0. Revue du témoin complémentaire avant usage, deux précautions appliquées au harnais privé et revues par r7. Aucun changement de comportement produit.

R4/R5 et Q9, `python -B build/iac064/c3/probe.py` lance `python -B tools/recovery_capture_probe.py`, code 0 en 49,739 s sur 8dea7a47. Blocage observé et reprise sur le même PID, état initial conservé dans la génération, profil et restauration contrôlés avec redémarrage, mutation validée sur la source à chaque taille. S4, cibles nouvelles hors réseau, inventaire iac064 vide avant et après. Pics échantillonnés et durées exploratoires sans seuil, un essai par volume. Voir note et valeurs brutes. Aucun résultat de cette tâche ne lève l’échec indépendant de 006.
