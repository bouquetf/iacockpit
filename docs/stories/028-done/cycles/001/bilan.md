# Story 028 · Cycle 001 · NO GO · CONTINUER

Première tentative sur deux, sans cycle antérieur. Environ 56 min entre le plan et le verdict selon les horodatages locaux. [Validation](../../validation/2026-12-27-1333-7fba426/index.md) de story/028 sur 7fba426. [Suivi et preuves](suivi.md).

## Deux environnements TEST distincts

Le journal SQLite sérialise les promotions et protège le rejeu pendant le nettoyage. Sur les deux tâches prévues, 001 est terminée. La 002 reste ouverte après une reprise par tâche. Les corrections HTTP et de rejeu ne suffisent pas à garantir la confidentialité et la bascule automatique.

L’audit a validé 141 tests Java, 80 web, 44 Chromium et 58 Python complémentaires. Clavier et axe satisfaisants sur les parcours vérifiés. Les preuves ciblées réutilisées couvrent 92 et 7 tests Python, 3 Node et 74 s sous Docker. Un échec intermittent de promotion a ensuite passé trois exécutions. Deux instances distinctes ont utilisé le même paquet sans reconstruction et survécu à l’arrêt de Jenkins. Les reçus et révisions étaient simulés.

## Décision proposée

Autoriser un cycle correctif P1 confié à story_realisation ou suspendre. Les marqueurs fictifs confirment deux fuites possibles, sans secret réel observé. [003](../../story/task-003-done.md) doit filtrer les erreurs Docker et [004](../../story/task-004-done.md) empêcher l’héritage du proxy. Ensuite [005](../../story/task-005-done.md) doit prouver une seule bascule automatique depuis Jenkins vers le paquet qualifié. Ne pas répéter 002 à l’identique.

## Portée

Certaines revues spécialisées ont partagé le contexte du validateur indépendant. Aucun dépassement de mandat constaté. Le verdict porte sur les modifications locales. Actualiser sur master (0745fbc observé) et revalider avant livraison. Le choix humain reste requis avant la suite.
