# Tâche 006 — ouverte

Base a9f96ce, 02h02 à 02h10 environ. Missions et candidats dans [suivi](suivi.md), préparation reconduite. Seul ajout des auteurs a6 puis a6b (story_realisation), `tools/test_recovery_contracts.py`. Aucun changement produit. Contextes vierges distincts, modèles et coûts non exposés. Lecture r6 puis r6b (story_relecture), contrôle i6 puis i6b (qa_increment).

- NFR: NFR-R-004 NFR-R-005 NFR-Q-009 NFR-S-004

## Résultats

- `python -B -m unittest discover -s tools -p test_recovery.py` donne 33 succès, code 0 en 25,765 s. Après refus des ACL temporaires Windows, relance autorisée hors bac pour exécuter les tests. Les 24 répertoires temporaires signalés ont été vérifiés vides puis retirés individuellement hors worktree.
- `python -B -m unittest discover -s tools -p test_recovery_contracts.py` sur 116922db, code 1 en 2,036 s. Dix méthodes vertes sur onze. Cinq sous-cas échouent, confirmés par r6 et i6. Empreinte du premier lancement de revue actualisée à la remise de l’auteur, fichier relu. Une seule reprise ciblée de couverture après les avis. Trois mutations supplémentaires et un nominal Compose.
- Même commande sur 45edfea6a737059777a7e2e10208060c39315c2919b47ddcf540640d106c8d13, a6b code 1 en 1,625 s, i6b code 1 en 1,798 s. Compilation mémoire réussie. Onze méthodes vertes sur douze. Huit échecs de sous-tests de la même méthode. r6b et i6b confirment les oracles. Relecture favorable sur SOLID, DRY, KISS, YAGNI et anglais. Aucune clôture possible.

## Portée

R4/R5 et Q9 attendent un refus explicite et vérifiable. Une suppression ou substitution isolée dans le manifeste est détectée. Après recalcul du pointeur pour isoler les contrôles de structure, la commande de restauration sur doubles renvoie 0 au lieu de 1 pour `format=true`, `format=1.0`, `created=42`, une chaîne pour `application` ou `excluded`, `catalog["."].directory=1`, `schema.postgres=170001` numérique et `database.tables.actions.rows=true`. Voir recovery_store.validate et recovery_postgres.restored. Ce résultat ne démontre ni perte de données réelle ni contournement d’une signature. Les trois nouveaux cas exigent le diagnostic générique, à préciser lors de la correction.

S4 et R4/R5, quatre scénarios Docker sur doubles préservent les témoins, dont refus de retrait après changement de tentative. Création après inventaire à réconcilier séparément. Quatre parcours de reçu vérifient les champs émis, la génération et les états healthy/failed sur installation promue, Compose et anomalies. Aucun lecteur produit de receipt.json. Les altérations sur disque concernent verified.json et le manifeste. Aucun déploiement.
