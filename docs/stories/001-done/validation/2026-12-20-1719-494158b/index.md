# Story 001 - GO avec réserves

Les six critères d'acceptation sont vérifiés. B07 est résolu. Deux réserves secondaires subsistent. Les quatre modifications exigent bien la révision côté serveur et React la transmet. Le contrat documente le 428 mais ne rend pas le paramètre obligatoire à la compilation. Après un transfert concurrent via API, l'interface peut proposer une cible invalide. Le serveur empêche le cumul des rôles et l'utilisateur peut rouvrir l'édition après actualisation. Ces écarts ne compromettent ni l'intégrité des données ni les parcours essentiels.

## Fiches ouvertes

| Fiche | Priorité | État | Agent | Après | Objectif |
|---|---|---|---|---|---|
| [M28](M28.md) | P2 | à corriger | fix_contrat | Aucun | Rendre If-Match obligatoire dans OpenAPI et les types générés |
| [M19](M19.md) | P3 | à corriger | fix_interface | Aucun | Recalculer les cibles après transfert concurrent et 412 |

## Périmètre et méthode

[Story 001](../../story.md), tâches 001 à 037 et [cycle 007](../../cycles/007/suivi.md), le 20 décembre 2026 sur master, HEAD 494158bbca867727b8e539cac36f518aaf73cdf3. Audit sans correction. Les 375 entrées initiales comprennent 31 ajouts indexés, 10 modifications hors index et cinq retraits de documents remplacés par leurs variantes terminées. Parmi les 340 fichiers non suivis figurent les ressources métier, les migrations V1.2 et V1.3, tout le web et les références visuelles. Intégrer le contenu local pertinent pour reproduire les résultats. Réglages IDE, outils d'agents et archives séparés du produit.

Deux agents sans historique. Le premier a réalisé qa_perimetre puis les passes régression, architecture, performance et couverture. Le second a réalisé qa_metier puis robustesse et sécurité. Navigation, accessibilité, exécution et contrôles statiques conduits localement. Pas de correction ni de régénération du client.

## Critères et preuves

| Attente | Risque vérifié et résultat |
|---|---|
| 1. Saisie et relecture | workflow.test.ts:3,37,95. Deux projets créés, édition projet et action puis rechargement et resélection. Le changement de projet ne transfère pas la saisie. |
| 2. Identité, état et échéance | ActionStateTest, ProjectStatusTest et ActionResourceTest:789,822. Transitions contrôlées et planification indépendante. UUID et IN_PROGRESS retrouvés après rechargement. |
| 3. Contexte secondaire | ActionResourceTest:129,250,319,674 et workflow.test.ts:95. Un seul rôle par projet, une seule occurrence du même UUID, retrait contrôlé. M19 concerne la liste proposée après un transfert concurrent via API. |
| 4. Droits, version et journal | GatewayTest, ProjectResourceTest:111,123,327 et ActionResourceTest:404,515,533,619. Lectures et écritures protégées par la passerelle, droits revérifiés au rejeu. Auteur, date, objet et changements journalisés dans la transaction. |
| 5. Conflit et rejeu | ProjectResourceTest:46,54,78,96 et ActionResourceTest:129,285,290,319,488. Une seule écriture validée en concurrence, rejet des versions périmées, restitution du résultat enregistré. ui.test.ts:58 vérifie la décision explicite après 412 entre sessions. |
| 6. Confirmation | action-form.test.tsx:77 et components.test.tsx:370. Attente du serveur, maintien du brouillon après échec. ui.test.ts:584 et suivants vérifient double Entrée, réponse perdue après création et rejeu sans doublon. |

## Rapprochement

[B07](../2026-12-20-1657-494158b/B07.md) résolu par 037. Comparaison de [before](../../../../../build/B07/before/) et [after](../../../../../build/B07/after/) sur operations.json et http.txt. Le POST projet annoncé en 200 est maintenant décrit en 201 avec Location et ETag. GET et PATCH unitaires retournent 200 avec ETag, les trois corps sont typés ProjectDTO. Les 400 des commandes concernées utilisent InputProblem en application/problem+json. Les consommateurs antérieurs qui lisaient violations doivent adapter leur traitement. ProjectResourceTest:169,177, ActionResourceTest:362,367 et InputValidationAssertions contrôlent le contrat et l'atomicité. Guide lignes 226 à 239.

Les 33 fichiers de web/src/generated sont identiques octet pour octet aux copies A et B. Les chemins et schémas de production concordent avec le schéma issu des tests, qui ajoute les chemins /test/actor, /test/gateway et Actor. [Preuves de 037](../../../../../build/B07/final/verification.txt) relues, 67 tests complets et 55 ciblés. Le script verify:api régénère les sources puis compare les fichiers suivis uniquement. Vérification en lecture seule ici, exemples HTTP non joués.

[Reprise antérieure](../../../../../build/validation/loop008-links-restart.txt) relue. Créations 201, PATCH 200, liaison et retrait 204, conflit 409, valeur préservée. CREATE ×3, UPDATE ×2 et un audit par ajout et retrait. Le journal ne montre pas la commande de redémarrage. Pas de nouvel essai de reprise du volume pendant cette passe. [M15](../../../../../build/validation/m15-023/) relu, audit.json et prod.json à zéro alerte à leur date. SHA-256 du verrou inchangé, 518E355CDD87CFB36B60FD810A59969472234C394D6952F77049FDBA71C660E3.

## Exécutions depuis la racine

Série avec Corretto 21 et PostgreSQL Dev Services sans réutilisation. Journaux sous build/validation/audit007-*.log. Les avertissements Gradle et Hibernate de dépréciation persistent.

- `.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'` code 0 en 38 s, 38 + 17 réussites. Puis `.\gradlew.bat build` code 0 en 53 s, Vite et Quarkus exécutés. [Dix XML](../../../../../build/test-results/test/) à 17 h 16, 67 tests sans erreur, échec ni omission. Conteneurs PostgreSQL distincts 2edb2f2b2ea6 et f7b8ecc1de27. SHA-256 du contrat de production identique à 037, 755ED8AE61EBAEFB89ABE1EC3ABA1D5B28F158A3AD050F3C6B7345C416B83793.
- `npm.cmd --prefix web test` code 0, 38 réussites. `npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint` code 0, sans diagnostic.
- `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1`, une exécution Compose avec PostgreSQL en mémoire et Chromium, sans publication sur l'hôte. [HTML](../../../../../build/validation/iac-ui-e9bbb75c7f06/html/index.html), [JSON](../../../../../build/validation/iac-ui-e9bbb75c7f06/results.json) et [traces](../../../../../build/validation/iac-ui-e9bbb75c7f06/artifacts/).

## Parcours Chromium

| Écran et saisie | Attendu vérifié |
|---|---|
| Liste vide simulée, 320×800, 390×844, 768×1024, 1440×900 | ui.test.ts:43. Message de liste vide, bouton désactivé et aucune largeur excédentaire. Quatre références visuelles comparées. |
| Liste et fiche, clavier et pointeur, 1280×720 | ui.test.ts:126, workflow.test.ts:3,95. Tab vers nom puis création, Entrée et sélection active. Renommage, modification puis rechargement sur stockage réel. Les données persistent, la sélection peut être refaite. |
| Changement de projet, pointeur et clavier à 390×844 | workflow.test.ts:37. Annulation puis abandon accepté. Une seule création dans Beta et aucune fuite vers Alpha. |
| Réouverture au clavier, bureau | ui.test.ts:165. Pour COMPLETED et CANCELLED, focus sur le titre puis le champ. Un renommage et conservation de l'état terminal. |
| Lecture indisponible sur bureau, clavier et pointeur | ui.test.ts:217,268,301. Après échec simulé, reprise sans écriture implicite. La cible du brouillon est protégée après 503 ou 403. |
| Liaison au clavier, bureau et 320×800 | ui.test.ts:351,398,469. Annulation et retour au déclencheur, puis refus simulé et succès réel. Le parcours depuis un contexte secondaire exclut le principal connu à l'ouverture. |
| Identifiants longs, 320 à 1440 px | ui.test.ts:541. Le texte agrandi par CSS jusqu'à 200 % ne provoque pas de défilement horizontal. |

Le clavier combine des parcours par Tab et des prises de focus ciblées. Les annonces vocales, le zoom natif et la manipulation tactile restent à apprécier humainement. Aucune certification WCAG. Pas de glisser-déposer ni de navigation par URL entre fiches.

Code 0 en 20,2 s pour 28 scénarios sans échec, omission ou instabilité. Pile supprimée et 28 traces lisibles. Les six rapports axe (vide deux fois, détail, panneau de liaison, refus et succès) comptent chacun zéro violation et zéro contrôle incomplet. Les dernières images des trois traces accessibility.test.ts montrent le contour de focus du projet au clavier, le contexte actif à 1280×800 et le retour à la ligne du titre et de l'UUID à 320×600 avec Edit visible.

Synthèse qa_synthese dans le deuxième contexte, recoupée localement. État Git et empreinte des 375 entrées identiques après les contrôles, avant publication.

## Limites et supervision

Compose publie l'application sur la boucle locale. Réserver le lancement direct à un environnement isolé car le processus écoute sur toutes les interfaces et l'identité est locale. La validation porte sur les ETag émis par le serveur. Les guillemets internes hors format et les caractères nuls échappés dans un client JSON externe n'ont pas été testés. Aucun écrasement par révision périmée ou incident de stockage n'en a été déduit.

ActionResourceTest:424 borne les lectures SQL du scénario testé. ActionService.java:62-69 vérifie chaque projet lié lors de l'écriture. Le coût augmente avec le nombre de liens et les listes chargent toutes leurs lignes. Pas de test de charge. Surveiller latences, volumes et taux de 403, 409, 412, 428 et 5xx ainsi que les doublons d'audit sans exposer de clés ni de corps. Revoir humainement les fichiers non suivis avant intégration. Décision finale réservée à l'équipe.

Reprise ciblée sur demande via `$validation-workflow-fr story 001 UI avec corrections fiche docs/stories/001/validation/2026-12-20-1719-494158b/M28.md`.

## Planification

qa_planification a repris le premier contexte. Contrôle initial, M28 sans attribution et M19 fermé par 027. La preuve nouvelle concerne la relecture après transfert concurrent. Deux tâches créées, M28 → 038 avec exemple HTTP et M19 → 039 pour ce cas complémentaire. Aucun réemploi, prérequis ou blocage. Ordre conseillé 038 puis 039, toutes deux disponibles et non exécutées. Le contrôle strict retourne 0 après retrait de la rubrique API sans objet de 039. Prochain numéro 040. Liens et profils vérifiés. Les six nouveaux documents portent le total Git à 381 entrées sans modification des fichiers antérieurs.
