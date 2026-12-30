# Contrôles de la story 040

Base a9f96ce, #039 intégrée par PR 65. [Story](story.md), [conception](conception.md), [exigences](non-fonctionnel.md). Un seul incrément API et client généré, une reprise au plus. Début 00 h 05, arrêt avant 02 h 05, heure de Paris. Aucun changement de .idea ou Git en écriture.

| Critère obligatoire | Cas nominal | Refus ou limite | Preuve |
|---|---|---|---|
| C1 | Une candidature a deux entretiens distincts | Minimum, maximum inclusifs, non entier, doublons, mauvais type | Unitaire et contrat généré |
| C2 | Résolution dans le seul document autorisé | Type inconnu ou extérieur, bornes inversées, accès retiré | HTTP et état PostgreSQL avant et après, aucun écho |
| C3 | Correction et relecture par Location, UUID et exemples stables | Exemple indexé hors borne, clé rejouée ou réutilisée sur changement | Playwright API, JSONB et intégration #039 |

Plan local privé build/iac040/demande.json. Les trois familles sont actives. Les preuves externes manquent initialement. En parallèle, unit couvre la validation Java, lint la compilation, Checkstyle, typage et ESLint, links les liens de la tâche. Relecture indépendante sur empreinte figée avant intégration. Integration couvre Quarkus et PostgreSQL, workflow vérifie les modules, tâches et registres, documentation confronte exemple et contrat. Runtime exige le parcours Playwright API sur paquet isolé, inspection la revue et la reproductibilité du client, publication le contrôle documentaire local de la matrice et des preuves, sans diffusion. La finale réservée seule lance build complet et npm test. Les guides fonctionnels attendent le GO.

JDK 25 et Gradle 9.9.4 hors ligne, dépendances web verrouillées et déjà installées, Node 24, OpenAPI Generator 7.28.0. Vérifier la disponibilité du JAR. PostgreSQL 17 local jetable iac040, ports dynamiques en boucle locale, une instance à la fois. Si une preuve manque, poursuivre les contrôles indépendants. Zéro échec, omission requise, divergence de contrat ou erreur nouvelle selon errors-v1. Relever les avertissements. IntelliJ recommandé, sans action sur une instance utilisateur.
Après succès à 2, vérifier 409 à 3 et 400 à 1 pour la même clé, car la validation précède le rejeu.
