# Story 080 — GO

Le 2 janvier 2027, l’audit de la [story 080](../../story.md) complète confirme la résolution de [B01](../20270102-121245-4406f0e/B01.md). Une décision apparue pendant la lecture de Git empêche désormais la remise à l’agent. La réservation reste visible pour rapprochement. Aucune fiche ouverte, aucune nouvelle tâche.

**Le lanceur partagé à huit règles doit rester arrêté.** Le [mandat initial](../../cycles/001/transmis.md) concernait uniquement 075 et 079. Le contrôle des deux attentes par le parent indiquait `external_pending` pour 075 et `dependency_missing` pour 079, sans réservation.

**Extension postérieure aux avis t2 et g2.** D’après le parent, le demandeur a ensuite autorisé la reprise après validation favorable pour les sept stories 029, 060, 065, 075, 076, 079 et 081. Voir le [suivi du cycle](../../cycles/002/suivi.md). Le parent prévoit une configuration isolée identifiée par son empreinte. Vérifier son contenu, les réservations et l’arrêt de l’autre lanceur avant activation. Exclure 083 et maintenir `STOP` sur la configuration partagée à huit règles. Cette extension ne change ni les sources auditées ni les avis antérieurs. Aucun lancement ou accès à un compte pendant cette validation. Ce verdict ne donne aucun droit de publication ni de livraison.

## Candidat et sources

- Audit v2 du [cycle 002](../../cycles/002/plan.json), politique `errors-v1`, tentative 2 sur 2. Racine `.`, branche `story/080-automatic-resumption`.
- Base demandée, base commune et HEAD identiques, `4406f0edffcdc851df7b02df3bf63981b093ad1e`. Candidat local sans commit. Index Git vide. Parmi les fichiers suivis, seul le plan d’implémentation change. Les ajouts hors Git comprennent le [guide](../../../../guides/reprise-stories.md), la story, ses tâches et justificatifs, puis les quatre fichiers ci-dessous. Aucun changement étranger constaté.
- Les objectifs de l’outil local viennent de la story, de la [conception](../../conception.md) et du [plan de qualité](../../qualite.md). Le [référentiel transversal](../../../../specification/exigences-non-fonctionnelles.md) complète ces sources. Les parcours du [produit](../../../../specification/specification.md) et l’ordonnancement de la [CI](../../../../specification/ci-cd-locale.md) restent inchangés.
- Les empreintes de la [tâche 001](../../story/task-001-done.md) et de la [tâche 002](../../story/task-002-done.md) correspondent aux deux plans. Les quatre SHA-256 correspondent au [reçu 002](../../cycles/002/task-002.md). Seul le lanceur conserve son empreinte du [premier audit](../20270102-121245-4406f0e/index.md).

| Sous tools/ | SHA-256 vérifié |
|---|---|
| resume_story.py (R) | `1a7d762eb362959619b517f87af9aade5314d37b0dede0e79fdb3124cde7f330` |
| resume_worker.py (L) | `5c088ba7f765610ee77eb47f8f8de903c11bf78c8f39f69c1c15123e2949ff5c` |
| test_resume_story.py (S) | `bb0858ca96fa240366c71c0853bc838b7fa09eda705198d0979ff8e214cf8938` |
| test_resume_worker.py (W) | `c3828591e9d8491f651390ab67690fd6055c66ea9a917e716eda2ee3f119720a` |

## Critères et couverture

Les renvois R, L, S et W indiquent les lignes des fichiers du tableau.

| Critère et tâche | Situation et résultat attendu | Observation et preuve |
|---|---|---|
| CA1 · 001 | Vérifier les attentes successives malgré une décision, une panne ou une dépendance absente. | Vérifié. S 136–145 et 402–407 isolent signal, décision et délai Git dépassé. W 98–112 confirme le traitement de la story suivante. L 73–104 et 120–129 ordonne les passages avec une pause de 300 s. |
| CA2 · 001, 002 | Lier session, story, cycle, révision, attente et preuve. Refuser toute dérive pendant la réservation ou la remise. | Vérifié. S 161–245, 272–307 et 359–400 contrôlent causalité, révocation, décision, réservation et SHA. R 233–284, S 345–357 et W 116–146 couvrent B01. W 148–160 refuse une ancienne attente après réouverture. |
| CA3 · 001, 002 | Réserver durablement avant remise. Une interruption ou un concurrent ne doit pas provoquer un second appel. | Vérifié. R 196–245 protège l’unicité dans SQLite. S 246–270 et 309–335 couvrent interruption, corruption, deux processus et clôture unique. W 162–189 confirme une remise sur deux passages et la persistance après révocation. |
| CA4 · 001, 002 | Restituer l’issue dans le mandat initial, sans exécuter de texte libre ni accorder de droits supplémentaires. | Vérifié à la frontière du lanceur. L 41–70 transmet une portée structurée et les consignes du workflow. W 30–96, 116–146 et 162–178 contrôlent motif, arrêt, résultat contradictoire et contenu transmis. Aucune observation d’un agent réel. |

### B01 clôturée par la tâche 002

Au cycle 001, une décision lors de la dernière lecture Git laissait passer une remise. Le reçu 002 rapporte les deux régressions ciblées avec 17 sous-cas en échec avant correction, puis code 0. La fonction `recheck_reservation` relit maintenant IAFlow après les lectures Git, vérifie la séquence, la preuve, la règle et le registre. Aucun nouvel accès Git dans ce contrôle après le dernier instantané. Huit dérives testées en S 50–87 et 345–357 et W 116–146 refusent le jeton à la réservation ou la remise et la clôture à l’étape suivante. Le témoin reste opérationnel. L’avis i2 consigné au reçu étend la vérification à 56 dérives et un témoin.

**Sonde indépendante v2.** À la racine, `python -B -` sur Python 3.13.7, code 0. Une série de deux appels à `tick` par cas avec la règle synthétique de S 19–47 et une base SQLite en mémoire distincte par cas. Doubles pour fichiers, politique, IAFlow, commandes Git et agent. Après le premier statut publié, à l’entrée de `ls-remote`, remplacer la ligne courante par une copie avec décision ou simuler une erreur de lecture. Dans le quatrième cas, simuler un dépassement de délai de l’agent. Intercepter chaque écriture du statut avant remplacement. Aucune occurrence du marqueur privé ni du jeton fictif dans les douze statuts ou les consignes transmises.

| Cas | Lectures IAFlow / Git | Appels agent / finish | Fin du premier puis du deuxième passage |
|---|---|---|---|
| Stable | 6 / 16 | 1 / 1 | completed puis completed |
| Décision tardive | 6 / 16 | 0 / 0 | blocked puis reserved |
| Relecture indisponible | 6 / 16 | 0 / 0 | blocked puis reserved |
| Délai de l’agent dépassé | 6 / 16 | 1 / 0 | blocked puis reserved |

Dans les trois cas incertains, le motif passe de `check-reservation` à `reconciliation_required`. Les fenêtres entre observations indépendantes de Git et d’IAFlow subsistent. La sonde vérifie l’ordre et les effets observables, sans garantie d’atomicité distribuée.

## Matrice non fonctionnelle

| Exigence et tâche | Critère et attendu | Résultat et preuve |
|---|---|---|
| NFR-S-001 · 001, 002 | CA2, refuser une décision tardive | S 345–357 et W 116–146, aucune remise ni clôture indue. |
| NFR-S-002 · 001 | CA4, éviter les données privées dans les sorties | S 116–134 et 246–252, W 30–33 et sonde v2 sur succès et échecs. Jeton limité à la réponse privée de claim et au registre local. |
| NFR-S-004 · 001 | CA3–4, relier action, preuve et issue | R 217–230 et 289–298, S 321–335. Le registre date la réservation et sa seule clôture. |
| NFR-S-006 · 001 | CA1–4, isoler les essais | Reçu 002 sur données synthétiques en dépôts jetables et sonde v2 en mémoire. Aucun agent réel dans ces essais. |
| NFR-R-001 · 001 | CA3, préserver un état cohérent | S 246–270 distingue interruption avant création, après commit et registre inconnu. |
| NFR-R-002 · 001 | CA3, ne produire qu’un effet | W 162–178 et témoin v2, une seule remise sur deux passages. |
| NFR-R-003 · 001 | CA3, écarter un concurrent | S 309–319, deux processus donnent un claimed et un reserved. |
| NFR-R-004 · 001 | CA1, motif visible et poursuite | S 402–407 et W 104–112, la panne isolée laisse passer le contrôle suivant. |
| NFR-R-005 · 001 | CA3, conserver les réservations incertaines | W 75–84 et 180–189, sonde v2 après délai dépassé. |
| NFR-Q-001 · 001 | CA1–4, aucune nouvelle erreur | Compilation des quatre ajouts sans diagnostic. Contrôles ci-dessous. |
| NFR-Q-006 · 001 | CA1–4, examiner la conception | Revue des modules et consommateurs ci-dessous. |
| NFR-Q-009 · 001, 002 | CA2–4, reproduire puis vérifier chaque correction | S 345–357 et W 116–146 passent après échec attesté au reçu. W 68–96 conserve les contrôles du cycle 001. |
| NFR-C-006 · 001 | CA2, lier les preuves à la révision | R 89–105, S 377–400 et quatre empreintes conformes. Aucune qualification de paquet. |
| NFR-C-007 · 001, 002 | CA2, refuser une preuve absente ou périmée | S 359–400 et W 116–146. Refus du changement de master et des huit dérives. |
| NFR-W-001 · 001 | CA1–4, adapter les contrôles au diff | Outillage local, tests Python et documentation. Exclusions justifiées ci-dessous. |

## Conception et diagnostics

**SOLID.** L gère cadence et exécution. R réserve et décide. Les modes dépendance et signal partagent un contrat de preuve, avec une branche explicite pour les fichiers de 075. Les doubles de lecture remplacent les adaptateurs sans hiérarchie. L utilise les opérations ciblées inspect, handoff_scope et finish. L’extraction de session_evidence en R 158–189 permet de contrôler le contexte sans dépendre de Git.

**DRY.** Les commandes et le lanceur partagent les mêmes prédicats. La réservation et la remise réutilisent R 261–269. **KISS.** La transaction SQLite se termine avant les appels externes, les issues admissibles sont explicites. **YAGNI.** Aucune nouvelle bibliothèque ni infrastructure. Les deux modules communiquent de L vers R sans cycle. Aucun changement de frontière entre modules applicatifs.

Toutes les commandes ci-dessous partent de la racine indiquée, sur le candidat local identifié plus haut. Les vérifications de v2 sont distinguées du reçu.

| Outil et périmètre | Commande ou méthode | Code | Erreurs / avertissements | Preuve |
|---|---|---|---|---|
| Git 2.45.1.windows.1 | git status --short --untracked-files=all, git diff --cached, git diff, git merge-base puis git diff sur la base fournie, git diff --check | 0 | 0 / 0 | Un fichier suivi modifié. Inventaire séparé des ajouts. |
| IAFlow 0.10.0 | iaflow doctor, iaflow capabilities, iaflow plan test | 0 | 0 manquant / 21 extensions locales modifiées | Liaison validation-workflow-fr active. |
| Python 3.13.7 | python -B - avec compile et collecte des avertissements, lecture AST et comparaison SHA-256 | 0 | 0 / 0 | Quatre fichiers absents de la base. Code, commentaires et tests en anglais. Aucun lint ni typage Python configuré trouvé dans les contrôles examinés. |
| Python 3.13.7 | python -B tools/workflow.py --story 080 puis python -B tools/workflow.py --missions docs/stories/080/cycles/002/missions.json | 0 | 0 / 0 | 15 exigences reliées, 27 skills et 42 profils vérifiés. Sept déclarations de mission. |
| unittest 3.13.7, reçu 002 | `$env:PYTHONPATH=(Resolve-Path tools).Path` puis `python -B -m unittest tools.test_resume_story tools.test_resume_worker tools.test_workflow` | 0 | 0 échec / avertissements inconnus | 43 tests en 1,325 s sur l’hôte après gel, soit 23 + 12 + 8. Résultats réutilisés après vérification des empreintes. Le reçu mentionne le refus Windows 5 sur les dossiers temporaires dans le bac à sable. |
| Python 3.13.7, v2 | python -B - sur les quatre cas de remise et sur les liens locaux | 0 | 0 échec / 0 avertissement observé | Douze statuts examinés, 37 liens locaux valides dans 14 documents avant création de cet index. |
| IntelliJ Project Default | Inspection recommandée sous errors-v1 | Non exécutée | Inconnu / inconnu, y compris faibles | Aucun export utilisé pour ce worktree. |

**Exclusions.** Java 25.0.5.1 constaté. Aucun changement Java, React, contrat applicatif, passerelle, isolation de projet, migration ou image. Gradle, Checkstyle, npm, packaging, Jenkins et rapports comparatifs Java ou web sans objet. Aucun écran ni état visible concerné. Navigation, accessibilité, navigateur, dimensions, clavier, pointeur, captures et axe non applicables. Aucune nouvelle exigence ajoutée. Pas de test de charge imposé. La sonde compte les lectures, sans mesure de latence. Pour la dépendance de 079 envers 075, le reçu relève six lectures IAFlow contre quatre auparavant à seize commandes Git identiques sur le scénario de dépendance. Chaque agent peut retarder le suivant d’une heure avant la pause de cinq minutes. Suivre la fraîcheur de status.json, le PID et les réservations en attente.

## Avis et contrôle final

- **qa_trace t2**, avis favorable à la clôture de B01. Deux empreintes de tâches, quatre empreintes du reçu, les régressions puis les 43 tests sont rattachés au bon candidat. Les contrôles du poste ne prouvent aucun lancement.
- **qa_governance g2**, avis favorable sur le mandat B01. Le [registre](../../cycles/002/missions.json) sépare l’auteur a2 et les relecteurs s2 et i2. Aucun dépassement observé dans les pièces examinées. Durées individuelles et coûts inconnus. La réactivation de la configuration partagée reste bloquée. Ni g2 ni v2 n’ont consulté la configuration privée.
- **Synthèse v2.** Les avis ont été transmis par le parent depuis des contextes distincts. Faute de créneaux, v2 a assuré localement et successivement les passes périmètre, métier, régression, architecture, robustesse, sécurité, performance, couverture, statique, exécution, non fonctionnel et synthèse. Aucune correction, nouvelle boucle ou délégation imbriquée. Aucune écriture produit.
- **Planification.** B01 → 002 terminée, sans récurrence. Les tâches 001 et 002 restent closes. Aucun constat à convertir, aucun prérequis correctif et aucune commande de reprise requise. L’unique livrable v2 est cet index.
- **Contrôle strict.** À la racine, `python -B .agents/skills/validation-tasks-fr/scripts/controle.py docs/stories/080/validation/20270102-123033-4406f0e/index.md --strict` donne le code 0, ordre vide, prochain numéro 003. Les liens locaux de l’index aboutissent. Les quatre empreintes, la branche et HEAD restent inchangés. Le parent a complété le suivi du cycle avec le mandat étendu et l’empreinte de la copie isolée. Vérifier qu’un seul processus utilise le registre avant toute reprise.
