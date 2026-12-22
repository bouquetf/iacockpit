# Cycle 018

## Résultats du 22 décembre

L’utilisateur confirme l’export demandé sur le projet entier, tests inclus, Project Default, et situe ActionResourceTest dans Java → Declaration redundancy → Unused declaration. Cette observation identifie la rubrique de ce test. Les XML ne permettent pas d’attribuer automatiquement cette règle à toutes les entrées sans identifiant.

Les 17 XML de build/validation/ide018/export (00 h 05 min 45 s) donnent 2 erreurs, 188 avertissements et 37 avertissements faibles hors diagnostics linguistiques. Voir summary.json, comparison.json, by-path.json et all-alerts.json sous ide018. Profil local inchangé depuis 017. Les 24 exemples et leur environnement passent le seuil brut. La [tâche 057](task-057.md) est clôturée.

Sur Java, 55 alertes en production et 81 dans les tests, soit 115 dans .xml sans identifiant, 20 dans unused.xml et une dans SameReturnValue.xml. Les cinq alertes d’instanciation disparues depuis 017 concernent StartupTest, AuditLogTest, GatewayTest, ActorProviderTest et FlywayMigrationTest. Les [analyses 047](task-047.md) et [048](task-048.md) partaient du lot 017.

Le périmètre élargi de la story atteint 176 avertissements contre 174 en 017. Aux 136 Java s’ajoutent 40 liens historiques de validation et de cycles, préservés en l’état. Le reste du projet compte deux erreurs de résolution de default dans les deux copies de talk-deck/templates/theme.css, huit avertissements et 34 faibles dans les skills, quatre dans openapitools.json et trois faibles dans docs/workflow-dev.html. Le rapport web/playwright-report/index.html existe toujours et ne figure plus dans les diagnostics. Aucune correction déduite de cette absence.

Le build Gradle sous Java 21 (`.\gradlew.bat build --warning-mode all`, build/validation/build018.log) réussit, 17 tâches à jour sur 18. Les 13 suites conservées totalisent 98 tests sans échec, erreur ni omission. Le passage unique de validate-ui.ps1 par ui18 (qa_execution, 00 h 04 à 00 h 07, code 0) donne 37 succès Chromium et 37 traces, six contrôles axe sans violation ni résultat incomplet. Voir build/validation/ui018.log et iac-ui-ea9e5403c56e/results.json. Les résultats du client sur copies figurent dans [052](task-052.md).

## Vérification de l’IDE et de la procédure de génération

La capture fournie par le propriétaire à 00 h 03 montre les options « JUnit static methods » et « JUnit test cases » cochées. « When entry points are in test sources, mark callees as » est réglé sur « used ». Le cadrage ne montre ni le nom du profil ni l’identifiant des 120 alertes. L’hypothèse de cases JUnit décochées n’est pas confirmée. Aucune modification du réglage demandée. Export de lot demandé sur les 24 sélections finales.

Le seul changement hors preuves du cycle est la procédure technique de génération dans docs/guides/gestion-projets-actions.md. Le correctif cumulatif build/validation/correctifs001-018.patch contient 45 fichiers. Le contrôle inverse à blanc réussit. Les fichiers de la livraison web ne sont pas modifiés depuis 017. Le contrôle ciblé sur le guide se trouve dans ide018/guide.json.

## Diagnostics de lot

Les contrôles de 047 et 048 identifient les 120 alertes du rapport .xml dont le champ id est vide, séparées des 20 de unused.xml et du retour constant. La [documentation IntelliJ sur Unused declaration](https://www.jetbrains.com/help/inspectopedia/UnusedParameters.html) précise que les vérifications dans l’éditeur ne couvrent pas systématiquement les membres non privés. L’absence d’alertes à la volée ne suffit donc pas pour conclure à un défaut d’IntelliJ. Le 22 décembre à 00 h 00, demande de consultation en lecture seule des points d’entrée de Project Default. Ne pas modifier le profil ni la sévérité.

Le parent a vérifié par lecture de HttpClientSelectedEnvironments que les 24 sélections correspondent aux noms des exemples sur leurs chemins définitifs, empreintes des exemples et du fichier de profils inchangées depuis 017. Voir build/validation/ide018/http-selected.json. Aucun autre paramètre du poste archivé. Le registre a été ajusté avant lancement pour éviter la collision du nom r52 avec une session antérieure.

Reprise explicitement demandée après [017](../017/bilan.md). Branche story/001-projets-actions a9341fc, base master 494158b. Correctif 017 vérifié à blanc. Conserver .idea/jpa.xml et db-forest-config.xml déjà indexés, le profil local, les documents et travaux extérieurs à 001. Nouvelles pistes indépendantes pour les tâches 047 et 048 sur la reconnaissance des points d’entrée Java et 052 sur les instructions techniques de génération depuis le JAR. Aucune publication.
