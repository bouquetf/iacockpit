# Contrôles obligatoires sur 8661456 et son incrément

Chaque ligne suit l’ordre des critères de la [story](story.md). Une preuve manquante bloque la validation.

| Critère | Nominal | Limite | Preuve |
|---|---|---|---|
|1|Projets visibles et conventions communes|Dépendance circulaire|Contrôle Gradle positif et négatif|
|2|Paquet avec client et contrat|Migration ou ressource absente|Comparaison au build témoin|
|3|Deux services sur base neuve|Redémarrage|Relecture projet et action|

Java 25, Gradle wrapper, Checkstyle sans avertissement, npm ci avec Node 22.20, check, lint et Vitest. Avant validation complète, tests Java sur PostgreSQL jetable, comparaison OpenAPI, parcours Playwright et inspections. Aucun changement visuel attendu.
