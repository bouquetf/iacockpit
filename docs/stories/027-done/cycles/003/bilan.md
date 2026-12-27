# Story 027 — cycle 003 — NO GO, PAUSE

**Ne pas promouvoir le paquet.** La perte d’un agent est désormais identifiable et le rejeu est vérifiable. Les deux builds verts restent bloqués sans revue indépendante du paquet exact. Les installations d’essai sont fermées. [Fiche de validation manuelle à remplir](validation-manuelle.md).

Le 25 décembre 2026, 08h38–10h37, soit 1 h 59 jusqu’à la décision. Tentative 1 sur 2 du nouveau mandat après [002](../002/bilan.md). L’unique reprise ciblée de 003 est consommée. Quatre causes persistent. Le [résultat](resultat.json) indique un blocage externe, avec décision humaine requise. [Audit complet](../../validation/2026-12-25-1034-97325e7/index.md).

## Ce qui a changé

Le registre conserve les révisions source et cible. Jenkins construit la combinaison lorsqu’elles divergent. Le navigateur vérifie le paquet sélectionné. La décision rapproche la tentative, le manifeste, les contrôles et la revue. Une consultation de l’archive ne vaut jamais approbation.

- **R01 résolu.** À 80 et 120 colonnes, l’opérateur lit `runner or admission unavailable`. Deux reprises conservent les preuves. Le rejeu lié à la tentative interrompue a réussi en 116 s.
- **R02 résolu.** Les deux phases affichent les seuls motifs publics et refusent un rapport remplacé après vérification. Les compteurs navigateur sont conservés.
- **B06 résolu.** Le précontrôle signale les dossiers 026 incomplets avant migration, sans modifier la base. Après intervention explicite sur une copie jetable, deux redémarrages et une admission simulée réussissent.

001 et 002 étaient déjà terminées. Aucune tâche supplémentaire créée ou clôturée. La [tâche 003](../../story/task-003-done.md) reste ouverte et [004](../../story/task-004-done.md) suspendue. Aucun changement de l’interface métier ou du contrat REST. Aucun commit, déploiement ou publication fonctionnelle.

## Validation manuelle à faire

**Préparation par le coordinateur.** Prévoir une session graphique isolée avec lecteur d’écran et relecteur indépendant. La fenêtre de 1 800 s garde Jenkins et ses archives disponibles. Elle ne sert pas l’application. Préparer l’accès au paquet exact avant l’essai, sans reconstruction ni exposition de port. Identifier tentative, build, cible, source, SHA testé, manifeste et SHA-256 du paquet. En divergence, choisir `combined/`. En cas de changement, interrompre la revue.

**Manipulations du relecteur sur deux projets fictifs.** La [fiche pas à pas](validation-manuelle.md) donne les libellés, commandes, observations à consigner et résultats attendus.

1. À 1 280 et 390 px, éditer et annuler au clavier, vérifier le retour du focus. Simuler un unique échec 503 lors de l’enregistrement. Avant toute nouvelle tabulation, relever l’annonce, le brouillon et le focus. Réessayer et vérifier le retour sur **Edit Project**. Au pointeur, vérifier qu’un double clic crée une seule révision.
2. Provoquer un conflit entre deux sessions. Vérifier la préservation du brouillon et le remplacement explicite. Lier une action à B, contrôler le focus sur **Create New Action**, puis naviguer entre les projets et actualiser.
3. Vérifier la redistribution à 320 px et le zoom natif à 200 %, le contraste, l’ordre et la visibilité du focus, l’accès sans survol. Noter les annonces réellement entendues au lecteur d’écran. Examiner toute règle axe incomplète. Conserver une preuve expurgée par essai et laisser en attente tout point non observé.
4. Relire l’échec et son rejeu, la trace expurgée, les rapports, les cinq comparaisons et les mesures de ce même build. Le relecteur communique par un canal distinct le SHA-256 de la revue approuvée. Le coordinateur revérifie les pointes et la décision locale. Seul `Promotion PASS` (0) confirme l’éligibilité à cet instant. Aucune fusion automatique.

## Preuves et limites

[Reçu et commandes](task-003.md) sur `story/027-evidence`, HEAD `97325e7bd8df14c89da8e64073d6458e58071605`. Empreinte des 26 fichiers confirmée, dont huit ajouts CI non suivis à inclure dans un futur candidat. Les branches et paquets témoins sont synthétiques. Aucun SHA de livraison.

Suite principale JDK 25, **132 tests réussis en 2 464,613 s**, plus 3 tests de cluster en 125,829 s. Les séries de 76 et 103 tests recoupent la principale. Aucun saut signalé. Commande B05 distincte différée, modules couverts dans la suite complète. Plan, registre et contrôle strict réussis.

| Domaine | Résultat et réserve |
|---|---|
| N1 | Blocage au contrôle final du paquet en 4,839 s. Aucun marqueur divulgué ni résidu détecté. Relecture humaine et substitutions exhaustives à confirmer. |
| N2 | [Trois refus d’architecture](qualification.md) sur quatre démontrés en réel. Les [témoins](diagnostics-temoins.md) distinguent alerte faible nouvelle, aggravation et déplacement exact. Le quatrième refus par décision complète reste à prouver. |
| N3 | [Deux copies](qualification.md), chacune avec 47 cas et 14 contrôles axe en 44,887 et 46,475 s respectivement, sans violation, résultat incomplet ni trace manquante. Caches hôte non attestés. |
| N4 | [Trois demandes](mesures.md) avant dernier filtrage des erreurs. Détection en 48 à 87 ms, collecte en 35 à 85 ms, une exécution par branche au maximum et deux au total. Durées Jenkins de 338,157, 215,060 et 186,914 s, sous 30 min. Les intervalles entre marqueurs de console servent à mesurer les chevauchements, le budget utilise la durée du build fournie par Jenkins. |

Le pic estimé à 4,02 cœurs pour un quota de 4 est calculé par lectures décalées. Relever aussi `cpu.stat`, les bases et la charge hôte pendant la session. L’absence de saturation et le cumul après reprise restent à confirmer.

IntelliJ Project Default sur `ci/` relève 136 puis 261 signaux dont 12 erreurs SQL supplémentaires. Les 126 ajouts et un retrait exploratoires ne constituent pas un classement complet selon regressions-v1. Examiner aussi les alertes faibles et grammaticales. Ne rien exclure sur la seule base des compteurs.

Après G01, le coordinateur a réservé Docker et le navigateur à ses seules exécutions. Aucun nouvel écart de mandat signalé. L’audit a réutilisé les preuves fraîches, avec les limites d’indépendance du [suivi](suivi.md). Le journal privé du test ci/test_build.py ligne 448 contient encore un type d’exception interne. Le filtrer avant toute diffusion. Aucun secret observé.

## Décision demandée

Les quatre points restent P0. Pour 003, story_realisation avec relecture qa_nonfunctional doit réunir B03 (revue humaine et mesures), B04 (comparaisons javac, Checkstyle, TypeScript, ESLint et IntelliJ sur cible et combinaison), puis B05 (revue authentifiée et décision sur ce même build). Après 003 et mandat distinct, fix_outillage et qa_statique pourront traiter D01 dans 004 sur le candidat local stabilisé. La mutualisation du classement des diagnostics peut attendre.

Maintenir la pause ou autoriser une reprise ciblée de [003](../../story/task-003-done.md) lorsque l’environnement graphique et le relecteur seront disponibles. Un nouveau cycle automatique sans ces moyens ne lèverait pas le blocage.
