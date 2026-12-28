# Story 062 · Cycle 005 · GO

[Résultat](resultat.json) · [Audit](../../validation/2026-12-28-0246-0178e43/index.md) · [Suivi et preuves](suivi.md)

RENDRE, première tentative sur deux de la série autorisée après la [pause du cycle 004](../004/bilan.md). Environ 36 minutes entre le début et l’audit du 28 décembre 2026. Une reprise ciblée. Temps individuels et coûts incomplets. Bilan recoupé avec bilan625.

## Distinguer une validation de cycle de celle d’une révision

Dans Story tracking, une équipe peut comparer la référence datée au plan actuel et distinguer les stories terminées, validées et intégrées. Le verdict du cycle disparaissait parfois à l’arrivée du SHA CI. Il demeure visible. Tant que la révision évaluée reste inconnue, Verify candidate revision indique la prochaine vérification. La révision ne reçoit aucune preuve indue et le compteur Validated reste inchangé.

Le collecteur Python, la passerelle Quarkus, le client généré et le panneau React séparent les deux verdicts. La reprise ciblée évite une incohérence en cas de modification concurrente grâce à une lecture unique de chaque fichier. Cette garantie porte sur chaque fichier séparément. La requalification de [001](task-001.md), première dans le plan, a attendu la correction B06 de [008](task-008.md). Les deux P1 sont closes. B01 à B05 et V01 revérifiés. Aucun report ni nouveau constat.

## Vérifications

Sur story/062, base 0178e43, 29 fichiers applicatifs du candidat d868b2a5. Une réservation à la révision 15. Trois échecs de reproduction atomique puis 21 tests Python réussis en 1,63 s. Gradle JDK 25 réussit 162 tests en 122,90 s, Vitest 95 en 8,35 s et Chromium 48 en 144,15 s. Aucun test ciblé recompté. TypeScript et ESLint passent en 2,31 et 2,63 s. Les quatre comparaisons errors-v1 reprennent des sources couvertes et configurations vérifiées, sans erreur ni avertissement des outils. Les notifications JVM et Quarkus sur quatre packages répartis restent à surveiller.

Le flux isolé passe en 174,02 s. La première sonde auxiliaire refusait à tort un lien interne légitime. Le complément clavier en 26,74 s confirme la section vide, le retour du focus et l’absence de transfert de preuve. Le passage de Story tracking à Edit Review à 320 px et le retour sont vérifiés. Les temps de suivi de 4 818 et 4 827 ms respectent les 6 s. Reprise après 503, retrait après 403 et une annonce DOM par fusion. Contraste minimal 7,79 pour 1 contre 4,5 requis et axe sans violation ni indétermination sur les panneaux examinés. Les six critères et 22 exigences sont couverts.

## Limites et décision à prendre

Deux projets synthétiques et droits simulés. Les propriétaires distincts avec fournisseur réel, le lecteur vocal physique, le zoom natif, les cibles tactiles, les inspections IDE et la charge prolongée restent hors mesure. Plusieurs passes complémentaires partagent le contexte de l’auditeur. Aucun dépassement de mandat identifié. Aucune tâche ouverte.

[Guide fonctionnel](../../../../functional/062.md) · [Journal vérifié](../../../../../CHANGELOG.md)

Choix proposé, préparer un commit local distinct pour master et requalifier le candidat propre. Après toute évolution du contrat, régénérer le client et rejouer le clavier. Publication sur demande, PR dédiée et Jenkins de confiance sur la révision exacte, puis nouvel accord avant fusion. Aucun envoi ni déploiement.
