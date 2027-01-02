# Story 080, cycle 002 — GO

Le 2 janvier 2027, deuxième tentative sur deux. L’[audit](../../validation/20270102-123033-4406f0e/index.md)
confirme les quatre critères et quinze exigences non fonctionnelles. Le
[résultat](resultat.json) indique `RENDRE` et appelle une décision humaine.
Aucune récurrence, pause ou tâche restante. Durée totale et coûts non mesurés.

## Ce qui change

Vous pouvez fermer la conversation d’une story inscrite. Le coordinateur
local vérifie ses prérequis et réserve la reprise pour éviter un double
lancement. Au [cycle 001](../001/bilan.md), une décision arrivée pendant la
dernière lecture Git pouvait laisser passer le travail. Ce défaut avait
entraîné le NO GO.

La [tâche 002](../../story/task-002-done.md), seule correction P0 du
[plan](plan.json), est terminée. Après Git, le coordinateur relit IAFlow
avant de délivrer le jeton et avant de transmettre le travail. Si le
contexte change ou si la lecture échoue, il refuse la remise et conserve
la réservation pour vérification. Le lanceur, le format des preuves et
les droits restent inchangés.

## Vérifications

Le candidat local sur `story/080-automatic-resumption` repose sur
`4406f0edffcd`, sans commit de livraison. Les empreintes des quatre
fichiers Python concordent avec le [reçu](task-002.md).

- Les deux nouveaux tests passent après 17 sous-cas en échec avant
  correction. Les 43 tests distincts passent en 1,325 s après gel, contre
  41 au cycle 001. Ils couvrent la réservation (23), le lanceur (12) et
  le workflow (8). L’audit a réutilisé ces résultats après vérification.
- La sonde indépendante confirme sur deux passages zéro appel et zéro
  clôture après décision tardive ou lecture impossible. À état stable,
  une remise et une clôture. Après dépassement du délai de l’agent,
  aucun second appel. Compilation Python, plan, missions et contrôle
  strict réussis. [B01](../../validation/20270102-121245-4406f0e/B01.md)
  est clôturée par revalidation.
- Les avis de traçabilité et de gouvernance sont distincts. Faute de
  créneaux, le même validateur a assuré les autres passes successivement.
  Remise à Codex simulée pendant les essais. Inspection IDE et Jenkins
  non exécutés. Suites applicatives hors périmètre.

## Remise en service et suite

Le [suivi](suivi.md) confirme qu’après le GO et l’extension explicite du
mandat, une seule instance isolée a démarré à 12 h 33, heure de Paris.
Cinq stories attendaient un signal externe (#029, #060, #065, #075, #076).
Deux attendaient une dépendance (#079 sur #075 et #081 sur #080). Aucun
appel à Codex ou Jenkins au premier passage. La configuration partagée à
huit règles reste sous `STOP`, #083 hors mandat.

Aucune correction obligatoire. Git et IAFlow restent observés séparément.
Le coordinateur doit vérifier toute réservation incertaine avant reprise
et relancer une seule instance après redémarrage du poste. L’ajout d’un
test permanent de confidentialité du premier statut en erreur reste facultatif.

Le [guide fonctionnel](../../../../functional/080.md) et les
[nouveautés](../../../../../CHANGELOG.md) sont liés et contrôlés. Le cockpit
affiche le GO et la question `080-delivery-scope`.

Autorisez-vous le commit de la seule #080, la publication de sa branche,
l’ouverture de la PR vers `master` et la validation Jenkins, sans fusion
ni déploiement, ou préférez-vous conserver la story en local ?
