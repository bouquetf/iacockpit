# Story 001 - GO

Les six critères d’acceptation sont vérifiés. Les deux réserves de l’audit précédent sont levées. Aucun constat ouvert, aucune fiche ou tâche supplémentaire. Les vérifications facultatives sont indiquées en fin de rapport.

## Périmètre

[Story 001](../../story.md), tâches 001 à 039 et [cycle 008](../../cycles/008/suivi.md), le 20 décembre 2026. Comparaison du contenu local à master, HEAD 494158bbca867727b8e539cac36f518aaf73cdf3. Avant publication, 390 entrées Git. L’index compte 31 ajouts. Les 15 écarts hors index comprennent cinq documents remplacés par leurs variantes terminées. Parmi les 355 fichiers non suivis, inclure à la revue les services projet, action et idempotence, V1.2 et V1.3, le web, les tests, les références visuelles et la configuration Docker. Les réglages IDE, les outils d’agents et les archives de validation sont distincts du produit. Le seul index Git est insuffisant pour reproduire ce résultat.

Deux contextes sans historique. Le premier a traité qa_perimetre puis qa_regression, qa_architecture et qa_performance. Le second a traité qa_metier puis qa_robustesse et qa_securite. Les passes qa_navigation, qa_accessibilite, qa_couverture, qa_execution et qa_statique ont été conduites dans le contexte de validation. Audit sans correction ni régénération du client.

## Critères et risques couverts

| Critère | Scénario et résultat vérifié | Preuves |
|---|---|---|
| 1. Saisie et modification | Créer deux projets et leurs actions, renommer puis recharger. Les valeurs sont conservées et les brouillons restent dans leur contexte. | ProjectResourceTest:215, ActionResourceTest:706, workflow.test.ts:3,37,95 |
| 2. Identité et état | Après planification et transition, même UUID, état indépendant de l’échéance. Réouverture interdite contrôlée. | ActionStateTest, ProjectStatusTest, ActionResourceTest:362,821,854 |
| 3. Liens | Principal facultatif selon specification.md:51,83. Un lien secondaire expose le même UUID une seule fois. Refus du cumul des deux rôles et choix explicite après transfert. | ActionResourceTest:129,250,319, ui.test.ts:469,541 |
| 4. Passerelle et journal | Refus de lecture sans droit même pour le propriétaire. Droits revérifiés au rejeu. Acteur, date, objet et changements journalisés dans la transaction. | SecurityGateway, ProjectResourceTest:111,123,328 et ActionResourceTest:436,547,565,651 |
| 5. Concurrence et rejeu | Deux créations avec même clé produisent une écriture. Réponse initiale restituée. Deux modifications concurrentes à clés distinctes laissent une seule version gagnante. | IdempotencyService:42–67, ProjectResourceTest:46,54,78,96 et ActionResourceTest:129,285,290,319,520 |
| 6. Confirmation | La saisie reste protégée en attente et après erreur. Après perte de réponse, une nouvelle tentative ne duplique pas la création. | action-form.test.tsx:51,78, components.test.tsx:316,370,401 et ui.test.ts:686,724 |

## Rapprochement avec le [dernier audit](../2026-12-20-1719-494158b/index.md)

[M28](../2026-12-20-1719-494158b/M28.md) résolu par [038](../../story/task-038-done.md). Dans [les preuves du contrat](../../../../../build/M28/), before.json omettait required pour If-Match. test.json et production.json déclarent maintenant required=true sur les PATCH projet et action, le POST et le DELETE de liaison. ActionResourceTest:368,395 et ProjectResourceTest:177 contrôlent comportement et publication. Les créations restent possibles sans cet en-tête. Les appels TypeScript qui omettaient ifMatch doivent fournir l’ETag courant, comme indiqué dans gestion-projets-actions.md:245. omissions.log confirme quatre TS2345 en copie, code négatif attendu 2. Les copies A et B et le client livré contiennent les mêmes 33 fichiers vérifiés octet par octet. Comparaison en lecture seule, exemples HTTP non rejoués.

[M19](../2026-12-20-1719-494158b/M19.md) résolu par [039](../../story/task-039-done.md). ActionForm.tsx:64–92,284–288 exclut le nouveau principal après relecture, vide le choix invalide et bloque la confirmation. Guide ligne 115. Le test simulé action-form.test.tsx:122 est recoupé par le parcours réel ci-dessous.

[Reprise du volume](../../../../../build/validation/loop008-links-restart.txt) relue. Créations 201, PATCH 200, liaison et retrait 204, conflit 409 et valeur préservée. Trois créations et deux modifications journalisées, un ajout et un retrait. La commande de redémarrage ne figure pas dans le journal. Aucune nouvelle vérification du volume persistant pendant cet audit. [M15](../../../../../build/validation/m15-023/) relu, audit.json et prod.json sans alerte à leur date, SHA-256 du verrou inchangé 518E355CDD87CFB36B60FD810A59969472234C394D6952F77049FDBA71C660E3. Aucun nouvel audit réseau.

## Exécutions depuis la racine

Série sur Corretto 21. Les journaux audit008-*.log sont dans [build/validation](../../../../../build/validation/). Les sorties standard d’erreur redirigées par PowerShell incluent des avertissements de dépréciation Gradle et Hibernate.

- `.\gradlew.bat test --tests '*ActionResourceTest' --tests '*ProjectResourceTest'` code 0 en 33 s. XML ciblés lus avant remplacement, 42 + 17 réussites.
- `.\gradlew.bat build` code 0 en 54 s. Vite via buildWeb, tests et packaging Quarkus exécutés. [Dix XML](../../../../../build/test-results/test/) totalisant 71 tests sans erreur, échec ni omission. PostgreSQL Dev Services isolé, réutilisation désactivée, conteneur 396eeb177271 pour la suite complète. Empreintes du schéma de test puis de production identiques à celles de M28. SHA-256 de production 5496E610E79D57268A05F19CC74A5D9C727B6F23E19DFC353BC0159F98AEB6D1, identique dans A et B.
- `npm.cmd --prefix web test` code 0, 39 tests dans six fichiers. `npm.cmd --prefix web run check` et `npm.cmd --prefix web run lint` codes 0, aucun diagnostic TypeScript ou ESLint. Aucun autre analyseur configuré dans le build examiné.
- `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` une seule exécution Compose avec Chromium et PostgreSQL en mémoire, sans publication sur l’hôte ni mise à jour visuelle. [Rapport](../../../../../build/validation/iac-ui-f39e98b86b6e/html/index.html), [JSON](../../../../../build/validation/iac-ui-f39e98b86b6e/results.json), [traces](../../../../../build/validation/iac-ui-f39e98b86b6e/artifacts/).

## Parcours Chromium

| Écran, dimensions et saisie | Attendu observé | Test |
|---|---|---|
| Liste vide simulée, 320×800, 390×844, 768×1024, 1440×900 | Message de liste vide, création inactive et largeur contenue. Quatre références comparées. | ui.test.ts:43 |
| Liste et fiche, clavier et pointeur, 1280×720 | Tab vers le nom puis la création, Entrée et sélection. Renommage, modification puis rechargement sur stockage réel. Les données persistent après resélection. | ui.test.ts:126, workflow.test.ts:3,95 |
| Changement de projet, clavier et pointeur à 390×844 | Annulation puis abandon explicite. Une seule création dans Beta et aucune fuite vers Alpha. | workflow.test.ts:37 |
| Action terminée ou annulée, clavier sur bureau | Focus sur le titre puis le champ. Renommage sans transition interdite. | ui.test.ts:165 |
| Échecs simulés de lecture et conflits entre sessions, bureau | Reprise sans écriture implicite. Conservation du brouillon et choix explicite après conflit. | ui.test.ts:58,217,268,301 |
| Liaison au clavier, bureau et 320×800 | Annulation et retour au déclencheur, refus simulé et succès réel. Le parcours depuis un contexte secondaire exclut le principal connu. | ui.test.ts:351,398,469 |
| Transfert concurrent depuis B, 320×800 au clavier, liste figée, stockage réel | Tab, Maj+Tab, flèche bas et Entrée sans focus forcé. Transfert A vers C, liaison vers C refusée en 412 puis GET 200. Alerte focalisée dans la fenêtre, choix vide et confirmation bloquée. Annulation, retour au déclencheur et saisie conservée. Après réouverture et choix de A, un seul POST 204 avec la nouvelle révision. Même UUID une fois par projet après rechargement, principal C et titre persistant inchangé. | ui.test.ts:541–641 |
| Identifiants longs, 320 à 1440 px | Texte agrandi par CSS jusqu’à 200 % sans défilement horizontal. | ui.test.ts:643 |

Code 0 en 21,1 s pour 29 scénarios sans échec, omission ou instabilité. Pile supprimée. Les 29 archives sont lisibles. La [trace de 039](../../../../../build/validation/iac-ui-f39e98b86b6e/artifacts/ui-choose-a-new-link-after-54bf9-ansfer-at-320px-by-keyboard-chromium/trace.zip) montre les réponses 412, 200 puis 204 sur l’action 759c761a-abee-4492-93e1-4b40334c7848. Les six analyses axe (vide deux fois, détail, panneau, refus et succès) comptent chacune zéro violation et zéro contrôle incomplet. Les vues finales des trois traces accessibility.test.ts montrent le contour de focus du projet au clavier, le contexte actif à 1280×800 et le retour à la ligne du titre et de l’UUID à 320×600 avec Edit visible.

## Limites et supervision

Le projet principal est facultatif. Le contrôle porte sur les ETag émis par le serveur et les réponses synchrones de l’application livrée. Les parseurs ProjectResource.java:110 et ActionResource.java:160 retirent les guillemets internes. Un client externe qui construit un en-tête mal formé pourrait ainsi fournir le nombre courant. Ce cas ne démontre aucun écrasement par une révision périmée. Le comportement sur réponse 202 hypothétique ne concerne pas les routes livrées. Réexaminer ces points en cas d’élargissement du contrat.

Lancement direct réservé à un environnement isolé car l’acteur est local et le processus écoute sur toutes les interfaces. Compose publie sur la boucle locale. Le verrou transactionnel sérialise les commandes de même clé. Les clés historiques sans acteur restent réservées. ActionResourceTest:456 borne les lectures sur le cas testé. Les listes chargent toutes les lignes et ActionService.java:62–69 vérifie chaque projet lié en écriture. Aucun test de charge. Surveiller latences, volumes, attentes de verrou, taux de 403, 409, 412, 428, 5xx et doublons d’audit sans exposer de clés ni de corps.

Les contrôles manuels facultatifs concernent la restitution vocale, le zoom natif et la manipulation tactile. Certains parcours utilisent une prise de focus ciblée. Les dialogues natifs sont traités par Playwright. Aucune certification WCAG. Pas de glisser-déposer ni de navigation par URL entre fiches. L’équipe garde la décision d’intégration après revue des fichiers non suivis.

Synthèse favorable du deuxième contexte sur les résultats transmis. Application locale de la grille qa_synthese et vérification de l’empreinte des 390 entrées Git, inchangée avant publication. Seul cet index est ajouté au dossier de validation.
