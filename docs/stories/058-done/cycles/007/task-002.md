# 002 · Positions, périmètre et coûts

Les huit comparaisons Java de 006 ont été rejouées sur les exports privés déjà produits. Avec les positions, sept correspondent. Le huitième reste refusé. PyCharm et Qodana Python s’accordent sur l’avertissement faible à la ligne 2, colonne 5 (décalage XML 4). Le contrôle rapproche le document SARIF d’origine et les résultats normalisés. Chaque triplet fichier, règle et position de départ doit être unique, même si les deux côtés contiennent le même doublon. Une gravité différente, une unité de colonne incompatible ou une ligne déplacée suspend la comparaison. Les diagnostics distincts à une autre colonne ou au même emplacement pour une autre règle sont acceptés.

## Reproduction du doublon

Sur les deux états d’un nouveau témoin ciblé à quatre processeurs, le XML IntelliJ contient deux UnnecessaryLocalVariable sur Example.java, ligne 1, décalage 69. L’alerte unused à 47 est distincte. La duplication vient donc déjà de l’export natif, avant toute normalisation. Sur les mêmes octets avec un processeur visible et une limite CPU de un, les deux exports ne contiennent plus ce doublon. Les pièces Java utilisées pour l’essai de l’adaptateur viennent de ce deuxième lot. Ce contraste n’établit pas à lui seul une cause interne à IntelliJ. Refuser toute nouvelle ambiguïté au lieu de supprimer des occurrences.

## Matrice et confinement

La [matrice](matrix.json) consigne les identifiants locaux des images Community JVM et Python, les empreintes des témoins, durées et domaines bloqués. Même profil Project Default. JDK Temurin Linux 25.0.5.1 du cycle 005. L’utilisation des images Community est limitée aux témoins autorisés sans réseau, sans jeton ni publication. Les dix passages comprennent deux échecs du lanceur Qodana JVM sans table SDK, puis deux succès avec table temporaire et initialisation explicite. Les résultats des passages échoués ne sont pas exploitables. Les quatre passages IDE aboutissent sans marqueur de domaine bloqué dans les journaux internes. Les essais Qodana signalent toujours la vérification d’une offre d’essai bloquée sur www.jetbrains.com. Aucune modification du mécanisme de licence.

Les [écarts par langage](../../../../guides/workflow.md#couverture-observée-sur-les-témoins-du-cycle-007) imposent les compléments IntelliJ. Une absence de diagnostic ne confirme pas une règle. Le script Gradle n’a pas de dépendances projet et présente des accès non résolus. Seules les images Community JVM et Python sont disponibles localement. Les plugins web et base de données du poste ne sont pas attestés sur ce worktree.

La revue a fait ajouter le rejet des journaux signalant une inspection omise ou en erreur, des nœuds XML ambigus et des unités de colonne incompatibles. Les tests de la suite du convertisseur et le rejeu privé confirment les refus. Les temps des 24 analyses historiques de 004 restent séparés de la nouvelle série.

## Coûts actuels

Les [12 paires](timings.json) portent sur le même jeu ciblé de huit fichiers par état. Empreintes identiques pour les trois séries de processeurs, lecture seule, plafond Docker de quatre CPU pour le chronométrage et -XX:ActiveProcessorCount=1 pour les JVM. Vérification de l’absence de conteneur Jenkins de test avant et après chaque paire. Trois conteneurs par moteur et par état, deux processus successifs par conteneur. Aucune duplication et mêmes positions par moteur et état sur les 24 passages, tous terminés avec code 0. Les secondes et les premières mesures ont des sorties distinctes. Les pics mémoire sont cumulatifs dans la paire. Les six mesures de chaque mode donnent des médianes de 33 705 et 13 128,5 ms pour IntelliJ avec warmup inclus à froid et 13 449 et 13 484 ms pour Qodana Python. Les mesures ne couvrent pas le projet réel. La vérification d’offre d’essai reste bloquée sur le réseau isolé.

## Reçu de contrôle

Sur 8da62e5, loc58 (fix_outillage) a modifié tools/qodana_report.py et tools/test_qodana_report.py. locr58 (qa_robustesse) puis integrity58 ont revu les corrections. La commande `python -B -m unittest tools.test_qodana_report` termine avec le code 0. Sans position, les premiers témoins avec doublon partagé ou ligne décalée étaient acceptés. Les tests de régression attendent maintenant un refus dans les deux cas.

- NFR-S-006. Données synthétiques, images épinglées, aucun réseau ni socket monté, volumes jetables retirés et configuration personnelle inchangée. Les tentatives observées sont consignées dans matrix.json et timings.json.
- NFR-C-008. Les XML, SARIF et journaux natifs restent dans les sorties privées hors dépôt. Les diagnostics et empreintes des succès et échecs restent lisibles hors ligne après destruction des conteneurs. Les contrôles de 006 ont été rejoués sur ces sorties.
