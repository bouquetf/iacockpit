# Contrôles de #034

C1–C3 obligatoires sur 7fba426. Pour chaque critère, reprendre le résultat nominal de la [fiche](story.md) et lui opposer ces cas limites.

Dialogue français sans Internet, refus de droit, panne et délai dépassé, deux requêtes simultanées. Vérifier les destinations et l’absence de sentinelle sensible dans les traces. Corréler temps, mémoire et backend réellement observé aux diagnostics locaux.

Conserver sorties et codes dans build, rapporter les écarts par SHA. Tests ciblés puis suite complète sur candidat relu. Python 3.13, JDK 25, Gradle wrapper, npm ci dans web et Playwright avec axe pour les parcours. Vérifier compilation, lint, contrat et diagnostics. Une simulation permet le travail local mais laisse ouverte la preuve réelle. Isoler ports, bases et volumes sous iacockpit034, vérifier le port 18034 avant usage.
