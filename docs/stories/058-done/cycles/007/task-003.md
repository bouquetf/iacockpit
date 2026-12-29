# 003 · Analyse anticipée de l’index

L’[adaptateur autonome](../../../../../tools/inspection_adapter.py) importe les deux inventaires contrôlés. Le mode [préparation](../../../../guides/workflow.md#préparer-les-deux-instantanés) produit les copies et la demande sans exécuter de code du projet. Les empreintes annoncées au premier plan doivent correspondre à la collecte, même si une approbation est remplacée puis rétablie. Les marqueurs des lanceurs et la version du JDK sont vérifiés sur les mêmes octets que leurs empreintes. Cette vérification ne prouve ni disponibilité en direct ni origine des rapports.

Les [huit vérifications avant correction des renommages](index-checks.json) portent sur un dépôt temporaire. Quatre fichiers suivis, profil, Java, Python et HTML. Les modules et le YAML sont fournis comme contexte séparé identique. Les XML proviennent de l’inspection Java réelle et les SARIF du moteur Python réel, également chargé du HTML. Le profil XML est vérifié structurellement. La comparaison utilise une approbation générée pour ce seul essai, sans homologation indépendante en production. Les instantanés exportés par --prepare et leurs requêtes sont vérifiés octet par octet contre les données déjà analysées.

Une première analyse anticipée importée est admise en 556 ms puis réutilisée en 399 ms. Altération de pièce et changement d’index suspendent le résultat. Après indexation des défauts HTML et Python, les copies sur disque sont corrigées seules. L’erreur HTML bloque en 572 ms sous errors-v1, avec un avertissement et un avertissement faible conservés. Une pièce indisponible suspend le contrôle. Son retour rétablit le blocage en 553 ms. Les temps internes excluent démarrage Python, production des pièces et revue.

La revue a conduit à reproduire puis corriger deux faux succès lors du remplacement d’inventaires, les marqueurs de lanceurs insuffisants et une double lecture de la version. Les cas de test sur dépôts jetables complètent les essais ci-dessus. Aucun hook installé ni branche publiée. L’activation dépend de la qualification de 002.

## Reçu de contrôle

Sur 8da62e5, adapter58 (story_realisation) intervient sur tools/inspect_index.py, tools/inspection_adapter.py et leurs tests. Relectures adapterr58 (qa_trace), integrity58 (qa_robustesse), puis validation indépendante de la story. `python -B -m unittest tools.test_inspection_adapter tools.test_inspect_index -v` couvre les deux contrats.

- NFR-R-003. Une concurrence sur l’index pendant analyse ou sauvegarde suspend la décision. Une destination de préparation existante n’est pas écrasée. Les essais du convertisseur refusent deux publications concurrentes sur la même destination.
- NFR-C-006. Les empreintes des deux instantanés, la référence Git, les règles, les versions, les exécutables et les inventaires sont rapprochés. Les contrôles Jenkins de livraison restent indépendants et ne sont pas déclenchés dans ce cycle local.
- NFR-C-007. Les essais d’altération, d’interruption et de substitution vérifient le refus même avec cache. Une préparation ne permet jamais le commit. Les contrôles restent manuels et un dossier incomplet après panne doit être écarté.

## Revalidation du renommage exact

Sur un déplacement sans changement d’octets, la comparaison doit retrouver les mêmes règles et le même moteur sur le nouveau chemin avant lecture du cache. Les tests ont reproduit une règle supprimée et une obligation IDE retirée sans blocage. Le contrôle réutilise maintenant la correspondance de review.moves sur les fichiers couverts. Les trois tests ciblés de renommage, règles et version JDK terminent avec le code 0. La version invalide 25.invalid est refusée.

Les [huit vérifications finales](index-verified.json) reprennent les mêmes pièces locales sur la révision corrigée. Les copies et requêtes concordent. Les huit codes et décisions sont inchangés. Import en 803 ms, réemploi en 476 ms, erreur indexée bloquée en 703 ms, pièce absente suspendue puis blocage rétabli en 675 ms. Les résultats avant correction restent archivés séparément.
