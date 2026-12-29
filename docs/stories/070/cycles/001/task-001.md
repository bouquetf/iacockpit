# Tâche 001 — Synchronisation de confiance

Cycle 001, 15 h 30 à 15 h 42, base 9a7b13e. Auteurs a701 puis a701b, relectures r701, i701, r701b et i701b. Modifications locales de ci/source.py, ci/sync.py et ci/test_sync.py. Aucun changement de branche. Le registre de préparation est référencé dans suivi.md.

Le champ origin auparavant refusé accepte une origine de confiance. La synchronisation restitue les SHA vérifiés ou suspend la publication. Mode sans origine inchangé. Plan et mapping NFR vérifiés manuellement pour la fiche historique.

- NFR-C-006 et NFR-C-007. Deux annonces concordantes, objets contrôlés et références exactes. Reproduction des suffixes avec et sans master dans build/070/001/a701b-baseline.log (code 1), correction puis 10 tests réussis dans a701b-green.log (code 0). Cible seule modifiée, origine absente ou objet corrompu couverts.
- NFR-C-010 et NFR-C-011. Dépôts synthétiques séparés, conservation des références étrangères, exclusion par verrou et nettoyage du verrou testé. Les trois piles ont retiré leurs réseaux et volumes. Les premiers essais Windows ont laissé des répertoires temporaires à qualifier dans build/070/001. Des objets sans référence peuvent subsister dans le clone après refus.
- Contrôles. python -B -m unittest ci.test_sync ci.test_ci, code 0, 46 tests en 110,577 s (build/070/001/full-b.log, sous-réseaux privés déclarés par build/070/infra). python -B tools/workflow.py --story 070 et git diff --check, code 0. La revue a confirmé la correction sans affaiblissement des assertions. Pas d’essai avec des identifiants GitHub réels. La tâche 002 raccorde le scan et les rôles.

Clôture locale du prompt task-001-done.md. Aucun verdict global.
