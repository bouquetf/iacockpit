# Contrôles de #032

C1–C3 obligatoires sur 7fba426. Pour chaque critère, reprendre le résultat nominal de la [fiche](story.md) et lui opposer ces cas limites.

Créer puis renommer un projet vide, parcourir les états et retrouver droits, liens et révisions après redémarrage. Refuser un projet interdit et une révision périmée sans écriture. Injecter une dépendance interdite dans une fixture.

Conserver sorties et codes dans build, rapporter les écarts par SHA. Tests ciblés puis suite complète sur candidat relu. Python 3.13, JDK 25, Gradle wrapper, npm ci dans web et Playwright avec axe pour les parcours. Vérifier compilation, lint, contrat et diagnostics. Une simulation permet le travail local mais laisse ouverte la preuve réelle. Isoler ports, bases et volumes sous iacockpit032, vérifier le port 18032 avant usage.
