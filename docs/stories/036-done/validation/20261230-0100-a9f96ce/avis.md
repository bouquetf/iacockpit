# Avis de validation 036

[Journal des vagues](suivi.md) · [Registre](missions.json) · [Mandat](../../cycles/002/plan.json)

Les noms courts désignent les classes de workspace/src/main/java/org/jaalon/iacockpit/project ou les tests de src/test/java/org/jaalon/iacockpit/project et gateway. Toutes les missions portent sur le candidat local 8130eba2 défini dans le journal. Le registre indique les plafonds. Le journal indique les intervalles communs aux missions conduites en parallèle.

## Carte et critères

- v21. Les 11 fichiers produit et tests sont dans la tâche 001, avec les deux compléments 002 et 003 dans InstructionJourneyTest. GitProfiles et ProfileManifest changent. Les trois classes InstructionService, InstructionPackage, InstructionEntry, le schéma instructions.schema.json et V1.7.0__instruction_journal.sql sont nouveaux. Même constat pour InstructionTest, InstructionJourneyTest et InstructionRepository. UpgradedMutationTest accompagne la migration. Aucun fichier généré, changement de dépendance, retrait ou renommage produit. Aucun autre appelant de production de la préparation CDI.
- v22. Profil approuvé en A, résolution par étape, changement de HEAD en cours de lecture et documents A attendus dans InstructionJourneyTest:71–100. Les références en dehors de la liste, du paquet ou des limites doivent échouer sans journal partiel, InstructionTest:54–124 et InstructionJourneyTest:169–178. Les contrôles de reprise après panne et de concurrence divergente se trouvent aux lignes 139–163 et 200–241. Le parcours de bout en bout démarre au service, le raccordement à la session relève de #037.


## Compatibilité et conception

- v23. GitProfiles:23–37 contrôle le mode, accepte 100644 et 100755 et refuse les liens 120000. Un lien ordinaire n’était déjà pas un manifeste. Cas théorique d’un lien dont le texte serait un YAML complet, désormais rejeté conformément au type de fichier requis. ProfileCatalog:27–55 retourne le signal rejected existant, ProjectService:112–115 conserve une sélection inchangée. Aucun changement de DTO ni de route. ProfileChoice.tsx:35–51 conserve les mêmes choix et signalements pour les profils supportés. Le profil ancien reste sélectionnable, InstructionJourneyTest:71–74,165–166. UpgradedMutationTest:80–99 vérifie la migration additive. Une vérification dédiée des trois modes du manifeste reste facultative.
- v24. SOLID. InstructionService:63–115 coordonne contrôle des droits, transaction et rejeu. InstructionPackage:34–61 résout les deux étapes et accepte des contenus extensibles par manifeste. InstructionRepository:40–48 respecte le contrat du lecteur réel, trois opérations applicatives suffisent, aucune exposition des entités. Git et JPA restent internes à workspace. Aucune nouvelle dépendance entre modules. DRY. La borne 16 est répétée dans InstructionService:67, InstructionPackage:96 et instructions.schema.json:25. En cas d’évolution, partager la constante Java et vérifier la concordance au seuil. KISS et YAGNI. Clé composite et journal immuable sans copie de texte, comparaison ordonnée et reprise depuis le SHA conservé. Aucune infrastructure de session anticipée.


- v25. R1–5. Persistance après lecture complète et verrou du projet, clé composite (InstructionService:63–84, migration:1–6). Échec intermédiaire sans ligne, rejeu identique sans duplication et concurrence divergente avec un conflit 409. Après la panne, restauration puis lecture ordonnée à A. InstructionJourneyTest:102–113,124–162,169–242. Le test borne la barrière et les attentes individuelles. La fermeture du pool peut prolonger un échec en cas d’appel durablement bloqué. Aucun blocage observé. En cas d’incident, vérifier l’annulation des tâches et la durée de fermeture.
- v26. S1–4,6,7. Contrôle du propriétaire et des droits serveur (InstructionService:63–94 et ProjectService:65–70). Sélection dans le catalogue et lecture bornée (ProfileCatalog:45–65, GitProfiles:23–58, InstructionPackage:46–103). Aucun texte dans l’entité de journal et assertions sur le marqueur synthétique dans les erreurs et la base. La garantie d’immuabilité s’applique au service et au modèle ORM. Aucune évaluation des écritures directes par un administrateur SQL. Dépôt Git bare de test uniquement, InstructionRepository:16–37.


- v27. Pour R règles et N références, la lecture complète demande 9 + 2R + 2N processus Git, soit 11 à 57, et au plus 448 Kio d’entrée pour 28 fichiers dont les deux manifestes. Le verrou projet couvre les lectures en préparation, y compris les rejeux identiques. Une consultation de journal ou un conflit ne nécessite aucun accès Git. GitProfiles:23–37,48–63, InstructionPackage:46–71, InstructionService:72–95. Estimations statiques, sans mesure de latence. Pour une exploration ultérieure, comparer deux préparations sur paquet maximal, durée totale, attente du verrou et nombre de processus.


## Couverture

v28. Les assertions sont adaptées à chaque risque. Le changement de HEAD intervient dans InstructionRepository:40–48. InstructionTest:54–124 vérifie l’ordre, les refus et les bornes de texte. InstructionJourneyTest:169–178 constate l’absence de journal partiel. Lignes 180–242 la barrière synchronise les départs, sans promettre un ordonnancement particulier dans PostgreSQL. Lignes 124–162 la panne simulée consiste à retirer le chemin Git configuré. Le test utilise l’acteur substitué et un catalogue configuré relié à un vrai dépôt Git temporaire. Pas de test de réception des textes en session. Les vérifications supplémentaires des modes du profil et de la demande au seuil de 16 références restent facultatives.


## Contrôles finaux

v29. Les quatre profils des rapports diag2 sont identiques par paire (SHA-256 abrégés 62d4d8e1, caafcf37, 462f01f7 et 786b35f5). Les quatre comparaisons sont favorables, leurs classes vides. report2.py initialise findings à vide et ne lit pas les messages du compilateur. Les journaux de référence diag/base-gradle.log et du candidat diag2/candidate-gradle.log ont donc été directement confrontés aux compteurs, notamment les 28 lignes classfile Vert.x identiques de chaque côté. Huit XML Checkstyle par révision, aucun diagnostic. Anglais conforme. Inspection IDE facultative hors mandat.


v30. Réservation unique et arrêt PostgreSQL vérifiés. gradle.log:22,66,158,184,190–191,268–269 dans build/iac036/iac036-final-e11d203b. 28 XML JUnit frais identiques aux copies, 217 tests réussis. Huit rapports Checkstyle frais, 103 fichiers sans diagnostic. Aucun marqueur synthétique dans les 135 sorties récentes examinées. Trois archives Quarkus contrôlées, migration, classes et schéma présents. Notification sur les paquets répartis Quarkus. Le contrôle complémentaire du coordinateur retrouve les mêmes résultats dans les XML et les éléments attendus des archives.


v31. Aucun seuil obligatoire manquant ou dépassé sur les mesures de 8130eba2. Isolation et reprise confirmées, aucun changement de CI ou de parcours UI, latence exploratoire. La fermeture du pool en cas d’appel bloqué demeure une limite de test hypothétique.


## Traçabilité et gouvernance

v32 favorable sur 23 obligations. 259 entrées applicatives et 16 de qualité recalculées, aucun écart au manifeste gelé. Quatre comparaisons fraîches pass. XML recomptés, incréments 32+38, 32+1 et 32+1 puis 217/217. Les assertions B01 et B02 du test existant sont confirmées sur la nouvelle révision malgré un nombre inchangé de tests. Les obligations S et R, Q et W applicables sont couvertes, A, E et C sans objet. Matrice jointe à l’index.

v33 favorable. Avant synthèse, 47 missions aux identifiants distincts et profils disponibles. Seuls a1–a3 ont des droits d’écriture produit, relecteurs indépendants et interventions successives. Reprise après accord A dans la limite de deux cycles. Pas d’exposition ou de publication observée dans les pièces examinées. Coûts et modèles indisponibles. Le registre et les rapports ne permettent pas d’établir l’isolation au-delà des traces fournies.
