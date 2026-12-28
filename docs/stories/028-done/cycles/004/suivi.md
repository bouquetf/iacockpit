# Reprise ciblée de 005

Sur story/028 à 0745fbc, conserver tous les changements préexistants inventoriés dans build/next028/initial.txt. Critères B03 et protocole inchangés. Le cycle 003 séparait le producteur du consommateur. La fenêtre privée de qualify_probe permet de garder les deux branches et les archives Chromium sur le producteur réel. Elle ne configure pas test-runtime.json. Activer TEST uniquement dans cette fenêtre après qualification, revue indépendante et accord sur chaque empreinte avant soumission. Aucune reprise de 002. Limiter la qualification à 1800 secondes et la revue à 1800 secondes. Aucun accès au Jenkins personnel.

Les 16 empreintes du cycle précédent dans build/wave4/a5.json correspondent. Aucun changement de code. Le coordinateur exécute la sonde ci.qualify_probe de confiance, avec plages dédiées via build/next028/probe.py. Les trois tentatives réussissent, maximum de deux exécutions simultanées et une par branche. Voir build/next028/jenkins.log. Revue des deux dernières tentatives en attente.

Le premier essai a été arrêté sans accord ni dépôt de revue. Les agents main028proof et review028proof ont vérifié leurs tentatives. Le second a relevé que les mesures hôte et moteur n’étaient pas enregistrées pendant toute la fenêtre. Aucune empreinte de cet essai ne sera réutilisée. Nouvelle exécution dans build/mon028 avec mesures de capacité Windows et Docker et détection des événements OOM, sur la même révision et sans changement de sources.

Les documents de cadrage inchangés du cycle 003 sont repris après comparaison octet par octet. La base du nouvel essai reste 0745fbc. Les rôles d’auteur ne sont pas intervenus sur le produit, seule la vérification ciblée de 005 est autorisée.

La seconde pile jetable de build/mon028 a généré trois paquets vérifiés, dont les archives sont conservées dans ce dossier privé. Les 137 relevés de capacity.jsonl couvrent la fenêtre Jenkins, espacement maximal inférieur à 7 s. Aucun événement OOM observé. Les mesures sont échantillonnées. Le précontrôle prewatch028 a conduit à renforcer la sonde privée de refus pendant l’attente, de rejeu simultané et de nettoyage par propriétaire. Aucun changement de code produit.

## Revue des paquets sur la seconde pile

Les agents monmain et monreview ont émis des avis favorables indépendants. Les inventaires de diagnostic couvrent 68 fichiers Java, 40 TypeScript et 28 ESLint par révision. Profils et journaux vérifiés. Les deux rapports du navigateur concordent avec les scripts de confiance du dépôt, profil 9b7b9a4ffa3cd225d72e18b5a24344d54a03681d54961e37012b8e50a3e28b20. Par paquet sélectionné, 47 cas et 14 audits axe, aucune violation ou analyse incomplète. Les manipulations complémentaires ne portent sur aucun changement de l’interface de ces branches synthétiques.

| Job | Tentative | SHA testé | Détection | Empreinte de revue |
|---|---|---|---|---|
| main 2 | 3433e6abe6664ac69907397da44813a0 | 4793de05452de1f5d3cd4c056d850a36c0549c3b | 80 ms | d145737948e687d7ce95c1f44c35721d72fd5f47cedcbf95a26f939a8af1968e |
| review 1 | d7e587ca59c8477aabcd254a2431ad0a | 489965a3e69bb90e2a0dd986ee9752014e517c1f | 140 ms | 1b17fee61e23ddfda589a5cc13d54bddde737eaf2700e7640d14472ca337974c |

Les pièces de build/mon028 restent privées. Les deux approbations sont demandées séparément pour TEST. Aucun paquet ne cible l’application personnelle.

### Résultat de la deuxième pile

Accords humains reçus pour les deux SHA-256 du tableau. Une première vérification de la sonde a échoué avant soumission à cause d’un argument de configuration, corrigé localement. Le watcher a refusé la copie du paquet et le reçu altérés. Les deux archives authentiques ont démarré, mais la vérification d’identité les a rejetées avant activation. Les deux demandes se sont terminées FAILED, motif Version check failed, nettoyage sans résidu. Le producteur a été retiré. Voir build/mon028/handoff.log et verified.log.

Le montage de la sonde copiait le seul commit de base 0745fbc, sans les deux fichiers locaux TestDeployment.java et TestDeploymentTest.java. La sonde de build/live028 les inclut désormais dans la référence commune du seul dépôt synthétique. Leurs empreintes brutes correspondent aux pièces de build/wave4/a5.json. Les deux objets Git normalisés sont consignés dans build/live028/inputs.json. Le contrôle de version reste inchangé. Le changement de révision exige deux nouvelles décisions indépendantes. Les deux précédentes sont caduques.

### Reprise avec identité TEST

Une mesure Docker illisible a interrompu la pile de build/live028 avant qualification. Après son retrait, build/final028 reprend le même périmètre et les mêmes vérifications avec une nouvelle mesure complète si une ligne de statistiques est invalide. Les seuils de contrôle sont inchangés. La racine synthétique e2c04c53126d7d22c7ebe21cf1a0bb1220aee344 contient uniquement les deux fichiers supplémentaires du lanceur de bannière et de son test par rapport à la base. Le serveur Git du projet ne reçoit aucun objet. La mesure concerne la réaction du service aux builds de cette installation, sans intégration sur master.

### Dossiers du montage avec bandeau

Jenkins SUCCESS et manifestes PASS, 123 relevés sur la fenêtre complète, aucun événement de manque de mémoire observé, concurrence 1 par branche et 2 au total. Les pics entre relevés restent inconnus. Les diagnostics ont été réexportés pour conserver les 28 avertissements classfile Vert.x identiques de chaque révision, associés au fichier qui importe Router. Chaque dossier vérifié couvre 70 fichiers Java, 40 TypeScript et 28 ESLint. Le coordinateur a revérifié les journaux et les profils du navigateur par integrity.py. Les avis indépendants livemain et livereview sont favorables pour leurs seules tentatives. Chaque paquet final contient le fichier TestDeployment.class selon marker.log. Le test Chromium du candidat ne vérifie pas à lui seul l’affichage du bandeau en environnement TEST.

| Job | Tentative | SHA testé | Détection | Empreinte de revue |
|---|---|---|---|---|
| main 2 | ed37fa1e880045ff961a7e6c56bd0d9a | 908aea505621d9cc756751a081dd16e8c31b03f9 | 59 ms | f0e49985221edaeb0a075bb786f07a86932bc0793bf59cd8baed35fa5b2c851c |
| review 1 | e0b63ca4959f421aa2240e176ca6f8cc | 3b568fcdcddf8dd5bf171469141a3bfaacfc47c1 | 112 ms | bf064d033737098cdaf40727b43c73876906f742fd4eef4b21b4d777b8550c64 |

### Bascule et démontage

Accords humains reçus pour les deux empreintes du montage avec bandeau uniquement en TEST jetable. Le dépôt par ci.evidence --approve-test n’a pas lancé directement la promotion. Deux scans sans reçu et le contrôle de la pointe dépassée ont précédé le dépôt. Reçu et paquet modifiés pendant l’attente ont été refusés avant tout démarrage. Après rétablissement des originaux le watcher a fait passer les deux demandes à ACTIVE. Le rejeu des décisions et deux scans simultanés n’ont pas créé de troisième instance.

| Job | Paquet construit et retrouvé dans le conteneur |
|---|---|
| main 2 | 450631fb4d5a9e09d780b875d5be2ebb314ee895b78fc80cafdc5b482bb70932 |
| review 1 | 8546112a296010b86ae0763f361e728a6f886d140a8a5fe6b7171a4fc7c3c7ea |

Après arrêt du producteur, contrôles de santé, version et fumée réussis sur les mêmes conteneurs. Une sentinelle par projet, aucune lecture croisée, rapports relisibles. Les entrées ACTIVE de history.json sont historiques. Les instances ont été retirées par propriétaire, inventaire TEST vide. Le démontage du projet ci025-84ff9847cd7441e3a663cc89856bbe18 a rendu 0. Le contrôle final filtré sur cet identifiant ne renvoie ni conteneur, réseau, volume ni image. Le contrôleur personnel est resté actif.

Preuves privées dans build/final028, notamment verified.log, handoff.log, history.json et evidence-sha256.txt. L’intégrité des 16 fichiers de référence est inchangée. Aucun déploiement personnel ni écriture Git dans le projet.

Les avis livemain et livereview ont été donnés par deux agents qa_trace en contextes distincts. Les deux autorisations humaines portent sur les empreintes exactes du dernier tableau, vérifiées de nouveau à la soumission et à la lecture de l’historique. Chaque draft.json sous main ou review contient context.job, build, parents, ref, requestedSha, testedSha, manifestSha256 et packageSha256. La combinaison main a pour parents 9d2e3bd56f302ff07647823c49e8ec9611850bc5 puis e196cb708d4c81d10c5dfbd0983cb500167ec64e. Le passage review est en avance rapide. Les sondes du montage jetable ont été exécutées par le coordinateur. Aucune réécriture du code de la story.

### Décision

L’[audit UI](../../validation/2026-12-27-2231-0745fbc/index.md) conclut GO avec réserves facultatives, aucune fiche ouverte. B03 résolu. Le contrôle strict a rendu 0. cycle.py bilan confirme la clôture de la seule tâche 005 et indique INCOHERENCE, car la tâche 002 est maintenue ouverte hors mandat. Elle couvre des critères obligatoires de runtime et de suivi. Elle ne peut pas être reclassée comme facultative. Une décision distincte sur 002 précède la clôture, la documentation fonctionnelle et toute livraison. Les modifications restent sur 0745fbc, à rejouer et revalider avant intégration.
