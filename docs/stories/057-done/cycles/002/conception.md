# Proposition de conception à vérifier sur la base 9664d2d

## Mesurer et réutiliser

Mesurer un rejeu complet avant activation. Examiner les conventions de ci/measure.py sans coupler les tests locaux à Jenkins. Placer l’instrumentation et le stockage local dans tools. Le workflow consulte les résultats par contrôle avant chaque relance. Recalculer dès que le périmètre ou les dépendances ne sont pas prouvés. Garder la preuve complète dans le répertoire local de validation et ne transmettre que le résumé aux agents. Les décisions de promotion restent propres au build de confiance.

Une attente externe mémorise le contrôle et son état. Sans nouvelle preuve, ne relancer ni outil ni agent. Traiter une preuve nouvelle une seule fois même après redémarrage. Le retour arrière consiste à ignorer le cache et à vérifier le même candidat intégralement.

## Contrat commun propos?

Utiliser le [contrat de preuve](../../../contrat-preuves.md) et tester le m?me exemple complet puis tronqu?. Conserver les tests ind?pendants de la branche voisine.
