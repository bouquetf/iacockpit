---
name: validation-workflow-fr
description: Orchestre des agents spécialisés pour valider une implémentation, une story ou un diff Git avant intégration, auditer les parcours UI (navigation, ergonomie et accessibilité) et produire des fiches de correction locales pour agents avec un verdict GO, GO avec réserves ou NO GO. À utiliser pour une validation complète après développement.
---

# Validation avant intégration

Pour les contrôles de sécurité, suivre la [procédure d’interruption](../../../docs/guides/workflow.md#interruption-pour-risque-cyber). Un refus `cyber_policy` ne déclenche ni nouvelle délégation du contrôle ni validation implicite.

- `$validation-workflow-fr` examine les changements locaux par rapport à HEAD.
- `$validation-workflow-fr story 001 base main` inclut les commits depuis la base commune et les changements locaux.
- Ajouter `avec tests manquants` pour écrire uniquement les tests ou `avec corrections` pour autoriser aussi les correctifs ciblés. Par défaut, auditer sans modifier les sources ni les tests. Les sorties de build ordinaires sont permises.

- Pour reprendre une anomalie, utiliser `$validation-workflow-fr story 001 UI avec corrections fiche <chemin vers ID.md>`. Sans autorisation de correction, ne pas lancer les agents de correction.
- Lire [Dossier de validation](references/dossier.md) pour la publication et les attributions. En audit, les livrables autorisés incluent le dossier, les prompts correctifs et les exemples HTTP associés. Distinguer ces documents des modifications produit lors des comparaisons Git.

## Préparer le dossier

Depuis la racine, relever branche, HEAD, `git status --short --untracked-files=all`, `git diff --cached` et `git diff`. Pour une base fournie, résoudre `git merge-base <base> HEAD`, puis comparer ce SHA au travail courant avec `git diff <sha>`. Inclure les nouveaux fichiers pertinents hors Git. Ne pas substituer une autre base silencieusement. Si le diff est vide, examiner la cible explicite ou signaler l’absence de périmètre sans verdict.

Normaliser le numéro de story sur trois chiffres. Lire `docs/stories/<id>/story.md` et les tâches sous `story/`. Distinguer les modifications étrangères. Consigner les exigences introuvables et continuer les contrôles possibles.

Lors de la revue statique, vérifier les changements de code, tests et commentaires selon AGENTS.md et CONTRIBUTING.md. En audit, signaler les écarts sans modifier les sources. La génération du guide utilisateur et du changelog appartient au workflow de livraison après validation.

Comparer le diff et le périmètre aux spécifications sources, y compris pour un audit autonome. Dans la matrice finale, faire vérifier par qa_trace chaque identifiant NFR applicable, le critère de story, la tâche, le résultat attendu, l’observation et la preuve du candidat. Justifier les exclusions. Une obligation applicable omise du découpage, non vérifiée ou en échec bloque le GO. Distinguer une proposition nouvelle à soumettre en spécification des obligations du dépôt et régressions avérées. Conserver les références dans les fiches correctives.

## Qualité du code

Pour chaque validation, appliquer la [grille de conception et de diagnostics](references/qualite.md). La transmettre aux agents des vagues 2, 4 et 6, y compris en contexte vierge. Inscrire les deux revues dans l’index. Rejouer les contrôles touchés après chaque modification, y compris des tests.

Relire [story-quality-fr](../story-quality-fr/SKILL.md) et [story-nfr-fr](../story-nfr-fr/SKILL.md) avec les décisions de la story. En audit autonome, reconstituer la stratégie en mémoire à partir des exigences existantes. Adapter les commandes ci-dessous à la pile et au système, sans réduire les obligations.

## Déléguer

Avant toute reprise sous `errors-v1` (ajouter `--policy errors-v1`) ou `regressions-v1`, vérifier les rapports selon la [synthèse locale](../../../docs/guides/workflow.md#synthèse-locale-des-comparaisons) en répétant `--reports` pour chaque outil prévu. Pour `wait` consigner le blocage et le jeton éventuel. À candidat inchangé sans nouvelle preuve, ne relancer ni commande, ni agent, ni cycle. À notification utiliser `--waiting <jeton>` si disponible. Sur `already-processed`, conserver le bilan sans redéléguer. Sur `resume`, reprendre une seule fois après accord explicite et respecter les règles de cycle. Sur `review`, examiner le blocage avant toute décision. Un verdict de régression reste bloquant.

Lancer un sous-agent distinct par rôle applicable ci-dessous. Conserver toutes les revues obligatoires. Pour les spécialistes conditionnels, motiver les missions par les risques du plan et du diff, justifier les exclusions et partager la synthèse expurgée avec les liens utiles. Le nom complet est le nom du fichier sous `.codex/agents/<nom>.toml` à la racine. Si le client ne propose pas les rôles nommés, lire chaque TOML et transmettre ses instructions à un sous-agent générique. Si la délégation est indisponible, effectuer les mêmes passes séquentiellement et le signaler.

Transmettre à chacun racine, base, cible, mode, consignes applicables et preuves nécessaires. Interdire toute nouvelle délégation. Demander pour chaque constat gravité, impact, preuve fichier et ligne ou commande et code de sortie, recommandation et limites. Attendre les résultats de chaque vague, en lots adaptés aux places disponibles. Si une place manque, réutiliser un agent disponible avec une mission explicite ou effectuer la passe localement. Ne jamais omettre silencieusement un contrôle.

1. Confier la carte du diff à `qa_perimetre` et les critères à `qa_metier` en parallèle.
2. Selon les risques et les [exigences applicables](../../../docs/specification/exigences-non-fonctionnelles.md), distribuer la carte et les critères aux profils concernés parmi `qa_regression`, `qa_architecture`, `qa_robustesse`, `qa_securite` et `qa_performance` pour des revues indépendantes en lecture seule.
3. Faire établir par `qa_couverture` la matrice critère → risque → test → résultat attendu. Si les ajouts sont autorisés, confier à `qa_correction` les tests prioritaires dans les fichiers de test uniquement.
4. Faire exécuter les contrôles rapides manquants par `qa_statique`, puis les suites et le packaging par `qa_execution`. Compléter les inspections et les contrôles non fonctionnels retenus avec `qa_nonfunctional` et les spécialistes de story-nfr-fr. Partager les preuves de la révision finale. Poursuivre les contrôles indépendants même après échec.
5. En mode corrections seulement, mandater le responsable indiqué dans le dossier sur les défauts confirmés du périmètre (uniquement les fiches ciblées si précisées). Un seul rédacteur à la fois. Après changement, actualiser le diff, répéter les revues touchées et relancer les contrôles concernés. Limiter à deux cycles de correction, arrêter plus tôt si aucun progrès ou si une décision métier manque. Ne jamais ignorer un test, réduire une assertion ou contourner un contrôle.
6. Confier à qa_trace la matrice finale et à qa_governance la vérification des mandats selon [la gouvernance](../../../docs/architecture/gouvernance-agents.md). Joindre les deux avis et le tableau non fonctionnel à l’index. Recontrôler l’état Git, signaler toute modification imprévue et invalider les preuves touchées. Transmettre à `qa_synthese` le dossier final et la grille ci-dessous. Vérifier son verdict avant restitution. Aucun commit, push, déploiement ou envoi externe.

7. Après le verdict, écrire localement l’index et les fiches selon [le guide](references/dossier.md), quel que soit le mode. Vérifier les livrables et l’état Git final. Donner le lien vers l’index, les priorités et la commande de reprise d’une fiche ouverte. Ne pas lancer de nouveau cycle.

8. Pour une story avec fiches ouvertes, appliquer [validation-tasks-fr](../validation-tasks-fr/SKILL.md) et ses [règles](../validation-tasks-fr/references/regles.md) sur le nouvel index. Utiliser le tableau des fiches ouvertes avec les colonnes Fiche, Priorité, État, Agent, Après et Objectif. Confier la planification à qa_planification. Respecter une demande explicite de rapport seul. Sans story ou sans fiche ouverte, ne créer aucune tâche.
9. Si la conversion est applicable, ajouter au nouvel index la correspondance stable entre constats et numéros, les créations, réemplois, dépendances et blocages. Employer des numéros simples pour que le renommage en -done ne casse pas les liens. Relancer le contrôle strict et vérifier Git. Distinguer une erreur de publication du verdict produit. Restituer le lien vers la première tâche disponible. Aucune exécution des nouvelles tâches pendant cette passe.

## Validation UI intégrée aux vagues

- Selon [NFR-A-007](../../../docs/specification/exigences-non-fonctionnelles.md#nfr-a-007), vérifier les parcours concernés sur ordinateur à 1280 et 1440 px CSS puis sur mobile à 412 px CSS. Recommander 1920 et 768 px ainsi que le zoom navigateur à 200 %. Réserver 320 px aux explorations facultatives. Un écart limité à 320 px ne motive ni NO GO ni fiche de correction obligatoire.

- `$validation-workflow-fr UI` force les deux revues sur les parcours indiqués ou, sans cible, sur le parcours principal de l’application courante, même sans diff. Ce qualificatif se combine avec la story, la base et les modes d’écriture.
- Appliquer le [choix des contrôles par risque](../story-nfr-fr/SKILL.md#avant-réalisation) au diff réel. Distinguer une suite UI exigée pour qualifier un paquet d’un changement du produit. Dans le premier cas seul, vérifier son exécution, ses résultats et leur rattachement au paquet sans déclencher les deux revues. Le mode UI explicite conserve les deux revues. Transmettre aux agents les états concernés, les preuves indispensables et les limites exploratoires.
- Après la vague 1, activer les deux agents si la demande, la story ou les changements affectent l’interface, y compris via API, droits, erreurs ou données visibles. En cas de doute, examiner le consommateur web. Sans impact ni mode UI, justifier la non-applicabilité des revues en conservant les suites exigées.
- En vague 2, déléguer en parallèle à `qa_navigation` et `qa_accessibilite` la préparation en lecture seule. Définir les parcours essentiels à partir des critères métier et des actions affectées. Transmettre scénarios et risques à `qa_couverture` avant la vague 3. Privilégier des tests Playwright par rôle et nom accessible, avec assertions sur le focus et le résultat métier. Respecter le mode d’écriture.
- En vague 4, après les commandes de `qa_execution`, reprendre les deux agents pour la vérification réelle. Partager les résultats E2E et compléter les contrôles non couverts dans un navigateur pilotable ou via Playwright. Utiliser des contextes et données distincts, en série si les ressources sont partagées. Si seul le parent pilote le navigateur, il exécute les scénarios et transmet les observations. Un contrôle statique ne valide ni le rendu ni le parcours clavier.
- Si le plan exige un paquet exact, utiliser sa suite isolée et ses rapports expurgés. Une reconstruction locale ne qualifie pas ce paquet. Ne pas doubler une preuve valide du même build.
- Sinon, pour les parcours applicables en vague 4, confier à `qa_execution` une seule exécution de `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` depuis la racine (utiliser pwsh sur les autres systèmes). Docker Compose construit la révision locale, démarre Quarkus et PostgreSQL en mémoire dans un projet unique, puis lance Chromium et ferme la pile. Ne jamais lancer la suite sur le localhost de l’hôte. Le port 8080 appartient au réseau partagé des conteneurs. En cas de blocage, conserver les preuves disponibles et signaler les contrôles manquants.
- Transmettre aux deux agents les traces, `results.json` et `html/index.html` du répertoire `build/validation/iac-ui-…` indiqué par le script. Distinguer les captures de liste vide simulée des parcours avec stockage réel. Analyser les violations et les contrôles axe incomplets. Ne jamais utiliser `-UpdateVisuals` pendant une validation. Cette option remplace les références visuelles et exige une demande explicite de mise à jour suivie d’une revue des images et d’une exécution normale.
- Pour une exploration complémentaire sur une URL de test isolée et confirmée uniquement, utiliser la skill `playwright-cli`. Depuis la racine, vérifier `playwright-cli.cmd --version` puis, après vérification de la cible isolée, lancer `playwright-cli.cmd -s=<session> open <url>`. Hors Windows utiliser `playwright-cli`. La configuration `.playwright/cli.config.json` sélectionne Chromium. Si la révision manque, indiquer `playwright-cli.cmd install-browser chromium` et utiliser Playwright Test pour les scénarios disponibles.
- Choisir une session temporaire unique par rôle et exécution. Réutiliser son option `-s=<session>` pour chaque commande. Combiner `snapshot`, `press Tab`, `resize 412 915` et `screenshot` selon le parcours. Reprendre un snapshot après les changements de vue. Consigner le focus observé et les chemins des preuves utiles sous `.playwright-cli/`. Toujours terminer par `close` sur la seule session créée, même après échec.
- Avant la vague 5, rapprocher les constats et compléter la matrice de couverture. En mode tests ou corrections, faire ajouter les tests de régression manquants dès cette exécution puis les lancer. Après toute modification pertinente, rejouer les parcours touchés sur la version actualisée avant la synthèse, dans la limite des cycles prévus.
- En vague 6, inclure une rubrique UI avec parcours, écran et état, navigateur, dimensions, mode de saisie, étapes, attendu, observé, gravité et preuve (assertion, trace, mesure ou capture anonymisée). Distinguer vérifié, échec, bloqué et non applicable. Un parcours essentiel impossible au clavier ou au pointeur, ou sans preuve indispensable, entraîne **NO GO**. Appliquer la grille commune aux autres écarts. Pour tout contrôle manquant, citer la source de son caractère indispensable. Un résultat axe incomplet demande une analyse ciblée, sans constituer à lui seul une violation. Conserver les échecs confirmés et les preuves obligatoires manquantes dans la décision. Signaler les vérifications manuelles exploratoires hors des blocages sans conclure à une certification WCAG.

## Commandes à adapter au dépôt

Vérifier les scripts actuels et les prérequis. Java 25 et Node avec dépendances web sont nécessaires au build complet. Sous Windows, utiliser `gradlew.bat` depuis la racine avec le préfixe `.\` et `npm.cmd` depuis `web/`.

- Backend et intégration Quarkus — lancer les tests ciblés via `./gradlew test --tests '<classe>'`, puis `./gradlew build` pour la non-régression et le packaging. Vérifier les suites réellement incluses dans les rapports Gradle. Examiner les tâches d’intégration supplémentaires si configurées.
- Web — selon impact, `npm test`, `npm run check`, `npm run lint` et `npm run build`. Gradle appelle déjà buildWeb via processResources. Éviter les doublons et les écritures concurrentes dans dist et les ressources copiées.
- Parcours utilisateur — suivre le choix de la vague 4 selon le livrable. Ne pas lancer verify:api sur les sources locales car il régénère le client. Vérifier le contrat en lecture seule ou sur copie isolée.
- Pour chaque commande, noter répertoire, résultat, code de sortie, compteurs disponibles et rapport. Distinguer erreur d’environnement et défaut produit.

## Décider

Rendre en français le verdict en tête, le périmètre, une matrice des critères avec preuves, les anomalies par gravité, les commandes et résultats, les contrôles bloqués ou non applicables avec justification, les changements apportés, puis les actions de revue humaine et de supervision.

- **NO GO** si diagnostic bloquant selon la politique du plan définie dans la [grille](references/qualite.md), comparaison requise indisponible après collecte ou revue, revue obligatoire incomplète, défaut bloquant, critère obligatoire non satisfait, build ou test requis en échec, ou preuve indispensable indisponible.
- **GO avec réserves** si toutes les exigences indispensables sont vérifiées mais qu’un risque secondaire ou une vérification facultative reste ouvert.
- **GO** si les critères et contrôles applicables sont vérifiés sans réserve ouverte.

Un contrôle non exécuté ne vaut jamais réussite. La décision d’intégration appartient à l’équipe.
