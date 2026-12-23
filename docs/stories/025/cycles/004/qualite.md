# Contrôles de la migration Jenkins

| Critère obligatoire | Cas nominal | Échec à détecter | Preuve |
|---|---|---|---|
| C1 | Compose autonome, 0 + 1 + 1 exécuteurs | Volume externe ou agent absent | Configuration résolue, API et inspection Docker |
| C2 | Deux SHA sur clone jetable | Événement concurrent, ref interdite ou paramètre falsifié | Historique dépôt/ref/SHA et refus avant agent |
| C3 | Reprise et relance liée | Perte de réponse, recréation du contrôleur | Corrélation de la file et des builds par identifiant |
| C4 | Mesures CI-1 | Agent perdu, dépassement du délai ou double lancement | Chronométrages et résultats réels Jenkins |
| C5 | Observation locale, cockpit indépendant | Arrêt acquitté puis annulé ou pipeline soumis utilisé | Test de démarrage, inspection des montages et témoins synthétiques |

Contrôles Python 3.13 (compilation, unittest), Compose, Pipeline réel, inspections IDE du contenu final avec avertissements. Tester les refus sur données jetables. Changement d’infrastructure sans modification de Java, de React ou de l’API métier. Conserver les preuves horodatées sans secrets. Un résultat du moteur précédent ne couvre pas Jenkins.
