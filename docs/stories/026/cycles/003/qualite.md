# Vérification du SHA sur copie propre

| ID | Nominal | Limite | Preuve |
|---|---|---|---|
| C1 | Jenkins pilote sur agent dédié et environnement jetable | Jenkinsfile soumis ignoré, aucun accès au contrôleur, à la clé ou au socket | Parcours Jenkins réel, inventaire des montages et réseaux, témoins synthétiques |
| C2 | Deux copies du même SHA avec outils verrouillés | Branche déplacée, fichier non suivi absent | Comparer les inventaires et résultats de deux tentatives |
| C3 | Contrôles rapides avant tests Java et web, migrations, OpenAPI et paquet | Compilation rouge ou client divergent | Chronologie, état et durée par étape, rapports Flyway |
| C4 | Consolidation et conservation des diagnostics | Avertissement obligatoire, test rouge, contrôle absent ou ignoré | Tests de statut et consultation après nettoyage, dépendances bloquées |
| C5 | Paquet relié au SHA, empreinte recalculable | Aucune ressource personnelle ni donnée d’une autre tentative | Manifeste et isolation sur jeux synthétiques |
| C6 | Wrapper racine complet et diagnostic ciblé | Rupture de bibliothèque détectée chez le consommateur | Rapport par module et arrêt avant packaging |

## Contrôles communs

Base bf0c614, Java 25, Gradle 9.9.4, Quarkus 3.40.2, Checkstyle 10.26.1, PostgreSQL 17 jetable. Poste sous Python 3.13 et Node 24.22.1, construction Docker sous Node 22.20.0. Les dépendances npm sont verrouillées par package-lock.json et le générateur par openapitools.json (7.28.0). Pas de dépendances web préinstallées dans la copie neuve.

- Chaque incrément vérifie son périmètre, les consommateurs affectés et le refus attendu, sans réduction des règles. Utiliser le wrapper racine avec installWeb, compileJava compileTestJava checkstyleMain checkstyleTest verifyModules et npm --prefix web run check puis lint. Zéro erreur et avertissement des contrôles obligatoires.
- Avant clôture, build Gradle complet, Vitest, Flyway sur PostgreSQL isolé, comparaison OpenAPI du serveur démarré par génération de confiance dans un arbre vide et comparaison exhaustive hors Git avec détection des fichiers ajoutés et supprimés, packaging. Rejouer les parcours web concernés, axe et clavier en cas d’impact. Conserver versions, codes, durées et rapports.
- Inspection Project Default sur les fichiers concernés dans la bonne racine, avertissements faibles inclus. Exiger zéro diagnostic et une preuve de couverture par le connecteur ou un export vérifiable à empreinte identique. Aucune dérogation transférée depuis 030. Signaler un contrôle manquant, sans compter une absence comme réussite.
- Pour toute évolution de l’outillage, documenter provenance, licence, acquisition initiale, isolation et témoin négatif. Aucun secret ni donnée personnelle dans les preuves. Ne jamais cibler la pile du poste.

Chaque ligne est bloquante. Les preuves sont à produire lors de la réalisation.

Compléter les tests Python de ci et les essais du cluster dédié. Les tests unitaires seuls ne prouvent pas l’isolation. Vérifier la détection, les limites de concurrence et la durée totale selon la [spécification CI](../../../../specification/ci-cd-locale.md).
