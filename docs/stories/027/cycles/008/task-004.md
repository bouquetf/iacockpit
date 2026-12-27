# 004 — attendus indépendants et multiplicité

Étude préalable D01 du 25 décembre, 23 h 52 à 23 h 57. HEAD 97325e7bd8df14c89da8e64073d6458e58071605, branche story/027-evidence. d8 en lecture seule et contrôles Python 3.13.7 du coordinateur sur [pièces privées de 007](../007/task-004.md), IU-263.9005.84. Aucun lancement d’inspection ni modification des originaux. Les relevés historiques ne qualifient pas le candidat actuel.

## Ce qui est connu indépendamment des fins reçues

Les deux .descriptions.xml de run-ref6 et run-can6 concordent sur 2706 règles, dont 2008 activées. Les attributs shortName, enabled, language, pluginId, pluginVersion, isGlobalTool et defaultSeverity sont identiques. Les catalogues ne spécifient ni les fichiers traités ni un nombre attendu d’exécutions par chemin. scope.tsv donne les filtres par fichier pour les chemins sondés. Les lignes Analyzing code in du journal identifient les 13 fichiers une fois chacun. Elles ne donnent pas les démarrages de règles.

Les neuf lignes SEVERE de chaque côté relèvent de deux groupes.

- Quatre lignes AppStarter. Subversion 261.22158.299 est incompatible, absent des extensions chargées. Le même bloc d’erreur apparaît dans le journal historique de 005 (préfixe SHA-256 6f14e5b013). Ne pas en déduire une absence des extensions JSON ou CSS.
- Cinq lignes InspectionsResultUtil. Descriptions manquantes pour 17 règles, toutes déclarées actives et rattachées à des extensions présentes dans les deux listes chargées. Onze pour com.intellij.database, deux PythonCore, deux org.jetbrains.kotlin, une com.android.tools.gradle.dcl et une com.intellij.spring. Quatre événements de fin par côté sur ci/registry.py pour PyShadowingBuiltinsInspection et PyPep8NamingInspection. La disponibilité de l’extension ne garantit pas la réalisation des autres règles. JavaScript et com.intellij.css sont chargées, les deux règles témoins figurent dans les catalogues.

Les seules règles locales explicitement marquées JSON et activées sont au nombre de 21. Sur web/package.json, 11 d’entre elles se retrouvent dans les 28 règles locales observées, les autres événements incluant des outils sans restriction à JSON. Ni cette intersection ni la langue seule ne définissent les attendus.

## Essai borné sur web/package.json

Contrat du témoin privé fixé avant lecture des TSV, une occurrence locale de PackageJsonMismatchedDependency par côté. La règle est activée pour JSON dans les catalogues, le fichier contient les dépendances, les filtres l’autorisent et le journal signale un passage fichier. **La multiplicité de un est une hypothèse du témoin contrôlé.** Aucun planificateur indépendant ne certifie ce nombre pour les exécutions réelles. L’expérience vérifie le comportement du précontrôle sous cette hypothèse. Elle ne constitue pas un verdict sur la couverture.

Coordinateur, scripts hors dépôt sous rule008/methods, préfixe SHA-256 de pre8.py 2aee90eccf1bd4e2. Copie privée control-6h, contenu de la référence et du candidat vérifié octet par octet. Commande python -B tools/diagnostics.py --target 074c8d215351a4f2e4d412e155ff2ed53ff906c1 <référence> <candidat> limitée au témoin à une règle. --snapshot stable avant et après. Les deux XML gardent chacun les 21 résultats et la même empreinte (préfixe 11ee8ed625c986). Sur duplicatas, le précontrôle compare les compteurs par chemin, identifiant et type au contrat, puis transmet complete. Le comparateur seul n’examine pas les TSV.

| Duplicata | Occurrences ref / can | complete ref / can | Code et résultat |
|---|---|---|---|
| Intact | 1 / 1 | vrai / vrai | 0, 21 avertissements inchangés |
| Règle retirée des deux côtés | 0 / 0 | faux / faux | 2, pending |
| Occurrence supplémentaire côté candidat | 1 / 2 | vrai / faux | 2, pending |

La liste des chemins reste identique dans les trois essais. Aucun dédoublonnage, aucun rapport global marqué complet.

## Divergence HTML à extensions constantes

Dans la seule paire finale de 007, docs/workflow-dev.html a un passage fichier signalé par côté. Contenus HTML identiques après normalisation de 40 fins de ligne CRLF (préfixe SHA-256 273ba5e94581fe). Aucun changement appliqué aux fichiers.

- Même ensemble de 2334 couples chemin et règle sur les 13 fichiers. Les quatre fins GLOBAL_SIMPLE excédentaires sont sur HTML, dans un bloc intercalaire sur le même thread 346. GoCoverageInspection, GoFixSlicesSort et GoFixUnsafeFuncs renvoient chacun zéro, CssUnusedSymbol renvoie -1, puis les quatre sont observées avec zéro. Les 35 fins GLOBAL_SIMPLE de la référence passent ainsi à 39. Les trois règles Go ne constituent pas une preuve de code Go dans le fichier.
- Vérification au moyen de javap du JDK 25 sur InspectionEventsKt de l’installation. Dans ces événements, les deux derniers champs sont durée en millisecondes et identifiant de thread. Ce ne sont pas deux horodatages. Le compteur -1 correspond à une collection indisponible. Le callback existe aussi sur une sortie exceptionnelle. Un -1 n’établit pas à lui seul la nature de l’interruption. Aucune entrée d’annulation ni identité de tentative ne relie ces événements.
- Deux blocs de 293 fins LOCAL de même contenu par côté, avec les quatre fins intercalées sur le candidat seulement. Deux autres fins LOCAL après le dernier bloc global. Deux événements CssNonIntegerLengthInPixels à un résultat chacun et deux GrazieInspectionRunner à deux résultats chacun des deux côtés. Pourtant le XML de référence contient un résultat pour chacune des règles CssNonIntegerLengthInPixels, GrazieInspection et GrazieStyle. Le XML candidat en contient deux par règle, identiques au résultat de référence après sérialisation des éléments. Le doublon affecte donc les trois diagnostics HTML ensemble. Aucun événement CSS local supplémentaire ne suffit à l’expliquer.
- Comparaison descriptive des autres jeux privés, sans les confondre avec la paire finale. Sur la paire 2, un seul bloc de résultats HTML et aucune fin négative. Sur la paire 4, résultats doublés et un -1 sur CssUnusedSymbol par côté. Sur la paire 6, seule la copie présentant ce -1 a les doublons XML. Cette coïncidence sur six jeux à extensions variables suggère une reprise partielle. L’ordre de lancement et la mise en archive par tentative restent inconnus. Le code 1 du témoin CSS reste conservé, sans conclusion de régression produit.

## Décision proposée

La recherche sur les pièces disponibles est épuisée. Il manque un plan indépendant par fichier et règle incluant la multiplicité, les démarrages et une liaison entre tentative, annulation et publication XML. Les seize fichiers filtrés ne sont pas exemptés, les niveaux Grazie 14 et 16 n’ont pas d’équivalence approuvée avec weak, warning ou error. Conserver les signaux. Demander au responsable de justifier la méthode ou une équivalence pour la révision considérée. Aucune répétition sur ces pièces. Revue de l’isolement et mandat distinct avant toute collecte complète. Les cinq comparaisons du candidat stabilisé et la synthèse restent à produire.
