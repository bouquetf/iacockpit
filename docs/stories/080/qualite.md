# Validation de la reprise

Le périmètre couvre un outil Python et le guide du coordinateur. Contrôler
ses entrées IAFlow, les références Git et la persistance SQLite avec des
doubles et des répertoires temporaires. Vérifier la concurrence, la panne
après réservation, la révocation de la règle et le maintien des décisions.
Rechercher les données sensibles dans les sorties. Vérifier compilation,
tests, liens et séparation des responsabilités. Les tests ne déclenchent
aucune action distante, aucun agent payant et aucun déploiement.

Le contrôle sur le poste consiste à vérifier les attentes en lecture seule
puis le plan de réveil. Un résultat bloqué ne compte pas comme un démarrage.
Pas de changement Java, UI, API applicative ni de migration de données.
Les tests Gradle et navigateur ne concernent pas ce diff.
