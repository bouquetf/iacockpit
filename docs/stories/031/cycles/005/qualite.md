# Accès, concurrence et rejeu

| ID | Nominal | Limite | Preuve |
|---|---|---|---|
| C1 | Identifiants et révisions dans foundation, politiques dans gateway, référence projet partagée | Dépendance inverse ou import interdit | Graphe Gradle, tests de frontière et contrats consommables par 032 et 033 |
| C2 | Alias soumis aux mêmes droits et arbitrage | Alias inconnu, panne ou accès direct refusé | Tests unitaires GW-01, parcours client GW-02, aucun appel direct en panne |
| C3 | Révision, résultat, audit et événement atomiques, rejeu stable | Deux commandes sur la révision 7, une seule gagne, panne transactionnelle | PostgreSQL, révision 8, conflit avec version courante, unicité et rollback CONC-01 |

## Contrôles communs

Base bf0c614, Java 25, Gradle 9.9.4, Quarkus 3.40.2, Checkstyle 10.26.1, PostgreSQL 17 jetable. Poste sous Python 3.13 et Node 24.22.1, construction Docker sous Node 22.20.0. Les dépendances npm sont verrouillées par package-lock.json et le générateur par openapitools.json (7.28.0). Pas de dépendances web préinstallées dans la copie neuve.

- Chaque incrément vérifie son périmètre, les consommateurs affectés et le refus attendu, sans réduction des règles. Utiliser le wrapper racine avec installWeb, compileJava compileTestJava checkstyleMain checkstyleTest verifyModules et npm --prefix web run check puis lint. Zéro erreur et avertissement des contrôles obligatoires.
- Avant clôture, build Gradle complet, Vitest, Flyway sur PostgreSQL isolé, comparaison OpenAPI du serveur démarré par verify:api sur copie dédiée avec détection des fichiers ajoutés et supprimés, packaging. Rejouer les parcours web concernés, axe et clavier en cas d’impact. Conserver versions, codes, durées et rapports.
- Inspection Project Default sur les fichiers concernés dans la bonne racine, avertissements faibles inclus. Exiger zéro diagnostic et une preuve de couverture par le connecteur ou un export vérifiable à empreinte identique. Aucune dérogation transférée depuis 030. Signaler un contrôle manquant, sans compter une absence comme réussite.
- Pour toute évolution de l’outillage, documenter provenance, licence, acquisition initiale, isolation et témoin négatif. Aucun secret ni donnée personnelle dans les preuves. Ne jamais cibler la pile du poste.

Chaque ligne est bloquante. Les preuves sont à produire lors de la réalisation.

Étendre les contrôles GatewayTest, ConcurrentPatchAssertions et ReplayAssertions. Vérifier le schéma vide et le passage depuis V1.3.0 avec données synthétiques préexistantes. Conserver la compatibilité des DTO, du client et des ressources. Voir la [recette](../../../../reference/specification-cockpit-local.md).
