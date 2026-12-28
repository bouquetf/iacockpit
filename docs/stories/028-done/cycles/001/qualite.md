# Contrôles de #028

C1–C8 obligatoires sur 7fba426. Pour chaque critère, reprendre le résultat nominal de la [fiche](story.md) et lui opposer ces cas limites.

Deux branches avec sentinelles différentes, succès rejoué, échec de santé, version ou fumée, paquet incomplet et ancien résultat tardif. Comparer les empreintes et inspecter ports, réseaux et volumes. Vérifier la survie à l’arrêt du seul Jenkins jetable.

Conserver sorties et codes dans build, rapporter les écarts par SHA. Tests ciblés puis suite complète sur candidat relu. Python 3.13, JDK 25, Gradle wrapper, npm ci dans web et Playwright avec axe pour les parcours. Vérifier compilation, lint, contrat et diagnostics. Une simulation permet le travail local mais laisse ouverte la preuve réelle. Isoler ports, bases et volumes sous iacockpit028, vérifier le port 18028 avant usage.
