# B01 — Réservation du candidat après remplacement

25 décembre 2026 à partir de 23h49. Branche story/066-validation, base edca17d, Python 3.13.7 Windows, JDK 25. [Plan](plan.json), [registre](missions.json), [fiche](../../validation/2026-12-25-2321-edca17d/B01.md). Modèles non relevés. Périmètre a1, tools/validation_reservations.py, tools/test_validation_plan.py et docs/guides/validation-locale.md. Aucun autre auteur.

## Preuves C3/N1

- Avant correction, a1 a reproduit quatre échecs sur vingt tests (code 1). Le coordinateur a obtenu un deuxième start indu à la première réapparition de A après A, B, C sur état disque synthétique.
- Après correction, état interne v2, conservation des arrêts par candidat sous verrou et remplacement atomique. Seul l’arrêt confirmé est retiré. Une révision antérieure est refusée avant écriture. Une ancienne révision v1 initiale est migrée à la prochaine écriture. Les révisions v1 ultérieures sont invérifiables et refusées. Format des demandes inchangé.
- `python -B -m unittest discover -s tools -p test_validation_plan.py` a1 22 tests en 6,449 s, i1 22 en 7,421 s, codes 0 après élévation Windows sur refus des répertoires temporaires. r1 favorable après vérification indépendante en mémoire. Réservation refusée aux révisions 4 avec suspension, 3 après changement de commande, 4 après deux remplacements, puis démarrage en 5, 4, 5 après confirmation. Chaque révision périmée conserve les octets intacts.
- Coordinateur, trois états neufs dans build/066-c2. Sur chacun, synchroniser puis réserver A, B et C éligibles, puis revenir à chacun dans cet ordre. Sur chaque retour, reserve échoue sans mutation. Deux processus Python locaux lancent retry-after-stop avec la même révision, un seul start, un refus puis join à la nouvelle révision. Neuf retours et neuf paires conformes, code 0. La confirmation d’arrêt est simulée, aucune finale Jenkins réelle, pas de test POSIX.
- `python -B tools/workflow.py --story 066` et `git diff --check` codes 0. Avertissements de fins de ligne sur les trois consignes du cycle précédent. Planification locale révision 2, aucune demande de promotion.

## Suites du prompt après avis favorable

23h53–23h55, Windows, élévation pour les répertoires Git temporaires, tous codes 0.
- `python -B -m unittest discover -s tools` 72 tests en 108,784 s dont 22 ciblés. N2 conforme sur les scénarios, N3 sur horloge simulée. Trois paires 6→3 contrôles simulés, calcul observé en ms 0,3157→0,5987 / 0,2791→0,4690 / 0,2764→0,4478. Aucun temps de qualification déduit.
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts` 16 en 1,013 s.
- `python -B -m unittest discover -s .agents/skills/story-docs/scripts` 4 en 1,303 s.

B01 vérifié, clôture locale de 001. I01 reste distinct et la livraison demeure interdite.
