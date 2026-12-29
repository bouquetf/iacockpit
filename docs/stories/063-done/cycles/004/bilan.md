# Story 063 · Cycle 004 · GO avec réserves

[Résultat](resultat.json) · [Audit](../../validation/2026-12-28-0245-0178e43/index.md) · [Suivi et preuves](suivi.md)

RENDRE_AVEC_RESERVES, deuxième tentative sur deux, environ 35 minutes du début à l’audit le 28 décembre 2026. Aucune pause ni reprise de suite. Les coûts et temps individuels restent incomplets. Bilan recoupé avec bilan634.

## Lire un échec dans Jenkins

Dans Build checks, un développeur retrouve la révision testée, les relances, les contrôles exécutés et les diagnostics disponibles. Il peut comparer les mesures au dernier build compatible après le nettoyage des agents. Le runner mesure, ci/report.py agrège et Jenkins présente les résultats du manifeste. La rétention des détails dépend des archives. La lecture laisse inchangée la décision de promotion.

Les trois blocages du [cycle 003](../003/bilan.md) sont levés. [007](task-007.md) étend la recherche de fuite aux consoles, [008](task-008.md) examine les résultats indéterminés d’axe et [009](task-009.md) qualifie leur résultat commun. Trois P1 closes, aucun report, aucun nouveau constat. B01 à B04 et V01 revérifiés.

## Vérifications

Sur story/063, base 0178e43, 17 entrées CI et 13 de qualité pour le candidat 8aef95eb. Une réservation à la révision 15. Les journaux de build/suite4/full attestent la finale en 15 min 33 s sous JDK 25. Onze commandes code 0, 44 tests Python dont 18 de rapport, 19 ciblés, 4 de python_checks et 3 d’intégration. Le cas Java volontairement rouge a bloqué les étapes suivantes. Cinq consoles ont été contrôlées après injection d’un témoin, deux avec des identifiants croisés. Aucune fuite détectée dans ces contrôles et les 40 JSON.

Douze parcours Chromium au clavier ou au pointeur. Huit analyses axe sur quatre états à 320 et 1280 px sans violation ni indétermination. Contraste minimal 8,89 pour 1. La sonde de comparaison corrigée avant gel utilise un rendu isolé. Les quatre comparaisons errors-v1 reprennent les mesures de sources inchangées, aucune régression. Les scripts CI sont contrôlés séparément. Six critères et 25 exigences rapprochés manuellement. Aucun dépassement de mandat identifié. Certaines passes de l’auditeur ont partagé le même contexte en complément des avis indépendants.

## Limites et décision à prendre

Les écarts chiffrés et l’interruption en cours de commande ont été testés sur modèle. Pas de mesure IDE, de charge ou de restitution vocale physique. Deux points facultatifs concernent la maintenance CI. Vérifier la concordance du plan Jenkins avec STAGES à sa prochaine évolution et tester la lecture simultanée du marqueur de démarrage et de la projection. Aucun défaut de concurrence reproduit. Aucune tâche ouverte.

[Guide fonctionnel](../../../../functional/063.md) · [Guide du workflow](../../../../guides/workflow.md#validation-jenkins-avant-fusion) · [Journal vérifié](../../../../../CHANGELOG.md)

Choix proposé avec ces réserves, préparer un commit local distinct pour master et requalifier le candidat propre. Publication sur demande, PR dédiée et Jenkins de confiance sur la révision exacte, puis nouvel accord avant fusion. Aucun envoi ni déploiement.

Voir le [complément de requalification sur master](requalification.md) pour le septième critère ajouté par la story 070.
