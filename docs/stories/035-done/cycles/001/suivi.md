# Suivi du cycle 001

Branche story/035, base 0178e43. Espace initial propre. Préparation et plan conservés. Une seule tâche 001, auteur dev035 dans [le registre](missions.json). Les modifications des autres espaces sont indépendantes. Les contrôles rapides sont confiés à l’auteur avant incrément et revue distincts. Aucune livraison autorisée. Les états de la validation locale restent dans build.

## Reprise ciblée unique et seconde relecture

increment035 a trouvé cinq erreurs no-undef après ajout du scénario. La reprise fix035 corrige les déclarations, compare les niveaux de revue et ajoute un moteur HTTP témoin côté serveur et le contrôle des journaux. JUnit 13, Vitest 2, lint, typage et workflow réussis après correction. Preuves dans build/increment035/fix-*.log. second035 donne son feu vert pour l’intégration isolée seulement.

Le test ciblé ProjectResourceTest.workflowSelectionUsesProjectPermissionsAndAtomicReplay a échoué au démarrage Quarkus. Hibernate refuse le mappage JSON global de la nouvelle colonne. Voir build/increment035/quarkus.log et le XML de build/test-results/test. Reprise consommée.

Sources et commandes dans [le reçu initial](recu-initial.md). Dernier inventaire dans build/inputs-3.json en révision 3. Tâche 001 ouverte. Aucune suite complète réservée.

Commandes d’intégration exécutées sous JDK 25 sur environnements isolés, codes 1 et 1.

- .\gradlew.bat --offline -x installWeb --max-workers=2 test --tests '*ProjectResourceTest.workflowSelectionUsesProjectPermissionsAndAtomicReplay' avec QUARKUS_HTTP_TEST_PORT=0.
- python -B tools/verify_project_profiles.py avec IACOCKPIT_PROFILE_TEST_SUBNET=10.232.202.0/28. La construction réussit mais le processus app quitte avec le code 1 avant les contrôles de migration et le navigateur. La sonde a retiré ses conteneurs et images. Voir build/increment035/docker.log. La cause exacte dans ce conteneur ne figure pas dans le journal.

## Vérification des missions

govern0178 a vérifié les registres et n’a relevé aucune écriture produit hors mandat. Les liens reviews ont été explicités après ce contrôle pour les missions existantes. dev035, review035, fix035, second035, increment035 et audit035 sont des sessions distinctes démarrées sans héritage du contexte. Un seul auteur actif dans cet espace à la fois. Les relecteurs ont eu accès aux preuves locales. La validation a utilisé des passes locales séquentielles, complétées par trois avis indépendants communs aux stories. Les durées individuelles et coûts exacts ne sont pas attestés par les reçus. Les limites de temps du registre sont des plafonds.

## Audit final

[Validation indépendante](../../validation/2026-12-27-2149-0178e43/index.md) et contrôles stricts réussis pour le dossier. Décision NO GO pour le produit. Après remplacement du XML initial par le contrôle d’intégration, le coordinateur a rejoué .\gradlew.bat --offline --max-workers=2 -I build/increment035/unit.gradle -x installWeb test --tests '*Profile*' avec chemins de rapports distincts. Code 0, 13 réussites, aucun ignoré ni échec dans build/increment035/unit-verified/xml/TEST-org.jaalon.iacockpit.project.ProfileTest.xml. Le rapport d’échec de ProjectResourceTest est conservé. Le démarrage et le parcours de migration restent bloquants.

La tâche 001 demeure ouverte. La tâche 002 est la prochaine correction proposée. Pas de documentation fonctionnelle publiée, de commit ni de déploiement. Reprise soumise à une nouvelle décision.
