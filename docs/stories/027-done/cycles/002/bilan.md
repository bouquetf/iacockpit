# Story 027 — Cycle 002 — NO GO, PAUSE

**Ne pas promouvoir le paquet.** La CI refuse la promotion sans revue indépendante. Après perte d’un agent, elle masque une partie du motif attendu et le test s’arrête avant de vérifier le nettoyage et le rejeu. Le [dépassement de mandat Docker](../../validation/2026-12-25-0148-97325e7/G01.md) interdit à lui seul un GO pour cette campagne.

Tentative 1 sur 2 de la nouvelle série approuvée après le [cycle 001](../001/bilan.md). Le [suivi](suivi.md) couvre 2 h 47, du 24 décembre à 23 h 04 au 25 décembre à 01 h 51, dont 13 minutes d’[audit](../../validation/2026-12-25-0148-97325e7/index.md). Le [résultat](resultat.json) motive la pause par un blocage externe. Plusieurs causes persistent, sans arrêt pour répétition ni épuisement du budget global. La reprise unique de 003 est consommée.

## Valeur et réalisation

Le [plan](plan.json) visait une reprise propre et une décision fondée sur le paquet réellement testé avec sa cible.

- [002 terminée](task-002.md) sans reprise supplémentaire. B01 et B02 clos après deux récupérations bloquées sans résidu, 41 370 comparaisons des règles de référence et trois tests de cluster reconfirmés. Jenkins et Python appliquent les mêmes restrictions sur les cas testés.
- [003 ouverte](task-003.md) après reprise. Le navigateur teste le paquet combiné. La CI lie la décision aux preuves du même build. Le refus sans revue est démontré sur données synthétiques. Le chemin favorable reste à établir.
- [004 suspendue](task-004.md) après 003. Aucune comparaison complète du candidat stabilisé.

Aucun changement de l’interface applicative ou du contrat REST. La migration SQLite v5 avec cible dans la clé exigera de vider la file, sauvegarder et mettre les composants à niveau ensemble.

## Vérifications et limites

Candidat local story/027-evidence, base et HEAD 97325e7, 17 fichiers CI suivis modifiés, sept ajouts CI hors index et guide technique. Aucun SHA de livraison. L’audit a réutilisé les campagnes du coordinateur. Les 110 tests réussis en 2 578,129 s après 002 sont antérieurs aux 123 tests en 2 035,560 s après 003, dont un échec. La suite distincte ci.test_cluster réussit ses trois tests en 141,055 s.

| Seuil | Résultat |
|---|---|
| N1 | Échec de test_lost_agent. Verdict BLOCKED correct, suffixe supprimé. Nettoyage, parent et succès du rejeu non revérifiés dans ce scénario. |
| N2 | Trois refus réels sur quatre. Alerte faible et simple déplacement encore simulés. |
| N3 | Deux copies froides, chacune avec 47 parcours réussis et 14 contrôles axe sans violation. Focus après erreur, annonces et zoom natif à 200 % à vérifier humainement. |
| N4 | Copies en 362,537 et 359,990 s. Trois admissions en 67 à 106 ms, pic de deux traitements, un par branche, sur une série sans navigateur. Saturation et durée cumulée après perte d’agent inconnues. |

Les exports JetBrains actualisés remplacent les totaux du prévol. Ni les totaux ni les contrôles Java, Checkstyle, TypeScript et ESLint préliminaires ne démontrent l’absence de régression. Les spécialistes UI ont repris leurs contextes respectifs. Le registre ne prouve pas l’isolation effective.

## Conditions de reprise

**G01, P0, décision humaine préalable.** Un agent de contrôle a lancé un cluster concurrent malgré son mandat hors Docker. Incident circonscrit, inventaire final vide pour ce test, aucune exposition constatée. La mesure concurrente a été écartée. La mesure isolée de 01 h 28 ne répare pas l’écart. G01 figure parmi les causes du résultat et reste hors des sept fiches produit. Revoir les habilitations, l’isolation et les preuves d’arrêt avec qa_governance.

1. [003 réutilisée](../../story/task-003-done.md), story_realisation, revue qa_nonfunctional. R01 passe de P2 à P0. Rétablir le motif public autorisé sans divulguer les motifs arbitraires. Terminer la qualification humaine et les mesures du paquet (B03), puis démontrer la politique sur la combinaison réelle (B04), tous deux P0. Confirmer les risques P1 sur les archives 026 incomplètes (B06) et la confidentialité des sorties (R02). Enfin, prouver la décision après revue indépendante du même build (B05, P0).
2. [004 réutilisée](../../story/task-004-done.md), fix_outillage, revue qa_statique. Après 003, obtenir et classer les exports comparables du candidat stabilisé (D01, P0). Collecte et revue uniquement.

Aucune tâche créée. La simplification des listes d’étapes Jenkins reste facultative. Aucune publication fonctionnelle sur ce NO GO.

## Décision demandée

Maintenir la pause ou engager la revue humaine G01 avant un nouveau mandat ciblé sur 003. Aucune livraison proposée.
