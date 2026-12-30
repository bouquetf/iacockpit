# Stratégie de validation de la tâche 001

Les codes ci-dessous renvoient aux [obligations transversales](../../specification/exigences-non-fonctionnelles.md) et à la [CI locale](../../specification/ci-cd-locale.md). Même attribution pour la story et la tâche.

| Portée | Critère | Protocole et preuve attendue |
| --- | --- | --- |
| C2, C3, C10 directs | CA2 | Recalcul sur intervalles semi-ouverts. Deux branches, un agent par exécution simultanée, pics 1 et 2, zéro accès croisé vérifié sur les trois rôles. Refus des observations sans chevauchement. |
| C6, C7, S4 directs | CA1–3 | Rejouer décision et contrôles d’identité. Toute absence ou substitution bloque, y compris sur une clôture. |
| C8, C11, S2, S6, R4 | CA3–4 | Tests hors ligne, aucune ressource externe créée, originaux inchangés. Conserver les contrôles de nettoyage et de fuite existants. Relire le diagnostic sans marqueur fictif et vérifier la reprise documentée. |
| Q1, Q6, Q9 | Tous | Compilation Python en mémoire, tests de régression et revue indépendante SOLID, DRY, KISS, YAGNI. |
| W1–5, W7–9 | Tous | Cadrage, revue, tests ciblés puis suite applicable sur les mêmes empreintes, audit, limites et éventuels constats hors périmètre au bilan. |

Bornes de [#027](../../../ci/qualification_metrics.py) par conteneur, mémoire en octets et /tmp en Kio. Runner 8 et 10 Gio, app 5 et 8 Gio, browser 3 et 2 Gio. Toute atteinte du seuil est une saturation. Vérifier les frontières sur deux relevés distincts minimum par conteneur, rôle et tentative. Pics entre relevés inconnus. Détection 60 s et durée 30 min indicatives, sans changement des arrêts techniques.

Une passe déterministe par jeu synthétique local Python 3.13, sans préchauffage ni charge. Conserver commandes, résultats et limites dans le reçu. Pas de nouvelle obligation. IDE recommandé. Hors périmètre par absence de changement des parcours, droits, stockage et frontières applicatives, les familles A, E et les autres contrôles S, R et Q. Aucune mesure réelle de la plateforme dans cette story.
