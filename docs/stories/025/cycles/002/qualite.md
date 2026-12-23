# Contrôles obligatoires sur 8661456 et son incrément

Chaque ligne suit l’ordre des critères de la [story](story.md). Une preuve manquante bloque la validation.

| Critère | Nominal | Limite | Preuve |
|---|---|---|---|
|1|Démarrage et arrêt sur clone|Aucun secret|Journal CLI|
|2|Deux SHA visibles|Doublon concurrent, branche interdite|Tests et historique|
|3|Reprise et relance liée|Arrêt avant traitement|Test SQLite sur disque|
|4|Détection et exécution bornées|Saturation et expiration|Séries chronométrées|
|5|Observation locale|Clone non fiable, cockpit arrêté|E2E isolé et contrôle des accès|

Python 3.13, unittest et compilation à chaque changement. Git et Docker locaux en intégration. Aucun changement de l’API, de la base métier ou du client, donc pas de suite React ou Java.
