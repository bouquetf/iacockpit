# Matrice de la tâche 003

[Exigences](../../../../specification/exigences-non-fonctionnelles.md) et [preuves du cycle](task-003.md). Les critères C1 à C7 suivent l’ordre de la story. Les résultats Jenkins portent sur la copie locale figée. Les vérifications de reprise sur les données historiques sont identifiées séparément.

| Référence | Critère | Attendu | Observation et preuve |
|---|---|---|---|
| NFR-A-001 | C3 | Utiliser toutes les fonctionnalités au clavier. Parcourir les actions sans souris. | 47 cas Playwright, navigation clavier et refus de sauvegarde |
| NFR-A-002 | C3 | Maintenir un focus visible et cohérent. Vérifier son ordre et son retour après chaque transition modifiée. | Retour sur Save dès la première trame, Tab, Maj+Tab, retour sur Edit et déplacement volontaire |
| NFR-A-003 | C3 | Donner un nom accessible aux champs et commandes. Contrôler leur rôle et leur nom dans l’arbre d’accessibilité. | Sélecteurs par rôle et nom des commandes et champs dans les scénarios du paquet |
| NFR-A-004 | C3 | Expliquer chaque erreur sans dépendre de la couleur. Vérifier le message et le champ concerné. | Texte des trois alertes vérifié avec le rôle alert |
| NFR-A-005 | C3 | Garantir un contraste du texte normal d’au moins 4,5 pour 1. Mesurer les couleurs dans les états concernés. | Six séries de neuf trames sur ordinateur, minimum 5,0017 pour 1 |
| NFR-A-011 | C3 | Éviter toute nouvelle violation axe. Comparer les résultats des états concernés et analyser les résultats indéterminés. | 14 contrôles axe, zéro violation, zéro incomplet |
| NFR-E-001 | C3 | Assurer l’usage sur ordinateur. Rejouer les parcours sur poste de travail. | Parcours à 1280 pixels au clavier et au pointeur |
| NFR-E-005 | C3 | Conserver la saisie après un refus d’enregistrement. Comparer le brouillon avant et après le refus. | Nom et description conservés sur les trois refus |
| NFR-E-006 | C3 | Signaler l’attente et empêcher les doubles envois. Retarder la réponse et compter les mutations. | État Saving, boutons désactivés et un seul PATCH avec If-Match |
| NFR-E-007 | C3 | Automatiser les parcours essentiels avec Playwright. Relier chaque parcours au rapport et aux assertions métier. | 47 cas et 10 compléments sur le même SHA-256 |
| NFR-S-001 | C1 | Contrôler les autorisations côté serveur. Tester accès autorisé et refus sans mutation. | Tests des accès anonymes et administratifs refusés, ci/test_cluster.py 269–271 et test_forbidden_before_post_and_revoked_retry |
| NFR-S-002 | C5 | Exclure secrets et identifiants sensibles des rapports et journaux. Rechercher un marqueur fictif après succès et échec. | Contrôles des marqueurs dans les sorties Jenkins et les rapports, check_outputs et test_defects |
| NFR-S-003 | C3 | Isoler les données selon les droits de chaque projet. Tester deux projets aux accès distincts. | ActionResourceTest 359–366, accès privés refusés. Réponse tardive sans transfert entre projets |
| NFR-S-004 | C1 | Tracer les opérations sensibles. Rapprocher action, contexte et résultat sans exposer de secrets. | Identité du build, branche, agent et résultat dans les manifestes |
| NFR-S-006 | C1 | Utiliser des données synthétiques en environnement isolé. Vérifier les cibles et l’absence d’effet sur le poste. | Dépôts synthétiques, communications internes et bases jetables |
| NFR-S-007 | C6 | Interdire tout contournement de la passerelle. Vérifier les frontières et le refus d’un accès direct. | Quatre tests GatewayBoundaryTest et refus sur 3a55381 |
| NFR-R-001 | C4 | Préserver la cohérence après interruption. Comparer l’état persistant aux états valides. | Annulation avant et après expiration, conservation du rapport quick |
| NFR-R-002 | C2 | Rendre idempotentes les opérations rejouables. Répéter une requête et vérifier un seul effet. | Trois admissions distinctes après reprise, rejeu des réponses sans double mutation, check_cancellation |
| NFR-R-003 | C3 | Éviter les écrasements silencieux. Soumettre deux modifications concurrentes et vérifier le conflit. | 412 avec valeurs courantes ou indisponibles, aucune réécriture automatique |
| NFR-R-004 | C3 | Rendre les indisponibilités compréhensibles. Vérifier l’erreur et la possibilité de reprise. | 503 et 412 suivis de GET 503, message et brouillon conservés |
| NFR-R-005 | C4 | Tester les mécanismes de reprise affectés. Interrompre puis reprendre et contrôler l’état final. | test_lost_agent, reprise réussie et manifeste parent intact |
| NFR-Q-001 | C7 | Éviter toute nouvelle erreur de compilation, typage ou lint. Vérifier les commandes et comparer les diagnostics. | Huit exports comparés, zéro diagnostic |
| NFR-Q-006 | C7 | Revoir systématiquement SOLID, DRY, KISS et YAGNI. Consigner pour chaque axe le constat ou la justification de non-applicabilité. | Relecture increment13, séparation lecture, comparaison et décision. Fragilité des substitutions hors produit |
| NFR-Q-007 | C6 | Interdire cycles et dépendances prohibées entre modules. Vérifier leur détection sur les frontières concernées. | Refus sur 79377b6 et 3e186c8 |
| NFR-Q-009 | C3 | Ajouter un test de non-régression à chaque correction automatisable. Vérifier le défaut puis la correction ou justifier la limite. | Aucun changement produit pendant 013, régressions couvertes par les tests de l’éditeur et du courtier |
| NFR-C-002 | C2 | Limiter à une exécution active par branche. Vérifier les intervalles sur demandes concurrentes. | Les deux intervalles main sont séparés de 245 ms |
| NFR-C-003 | C2 | Limiter à deux exécutions actives sur le cluster. Mesurer le pic global. | Pic réel de deux sur main et review |
| NFR-C-006 | C1 | Relier les preuves au candidat exact. Vérifier SHA, parents, pipeline, build et empreintes. | Manifeste, paquet, parents et revue reliés au build main 2 |
| NFR-C-007 | C4 | Bloquer la promotion si une preuve obligatoire manque, est périmée ou incohérente. Tester omission et substitution. | Sans revue code 2, refus sur quatre copies modifiées, original intact |
| NFR-C-008 | C5 | Conserver les rapports après échec et nettoyage. Relire le diagnostic expurgé hors ligne. | Résumés des quatre refus, lecture après nettoyage dans test_lost_agent et check_cancellation |
| NFR-C-010 | C1 | Isoler les exécutions concurrentes. Vérifier l’absence d’accès croisé aux réseaux, volumes et données. | Séparation simultanée des runners, applications et navigateurs |
| NFR-C-011 | C1 | Ne laisser aucune ressource résiduelle après nettoyage. Comparer les inventaires avant et après. | Inventaire final sans correspondance pour les 70 identifiants du cycle |
| NFR-W-001 | C7 | Limiter les contrôles aux exigences applicables. Justifier les exclusions par le périmètre et le diff. | IDE et zoom natif facultatifs, lecteur d’écran exclu du protocole |
| NFR-W-002 | C7 | Définir les exigences produit à la spécification. Vérifier les liens entre source, story, tâche et preuve. | 40 liens retrouvés par tools/workflow.py --story 027 |
| NFR-W-003 | C7 | Soumettre toute exigence nouvelle à arbitrage utilisateur avant de la rendre bloquante. Conserver la décision. | Arbitrages du cycle 012 conservés, aucune nouvelle exigence imposée |
| NFR-W-004 | C7 | Laisser les explorations non réalisées hors des blocages. Les identifier séparément au bilan. | Aucun blocage sur les explorations facultatives |
| NFR-W-005 | C3 | Accepter une preuve automatique suffisante sans répéter la manipulation. Vérifier que l’assertion couvre le résultat. | Revue sur traces, mesures et tests sans répétition manuelle |
| NFR-W-007 | C1 | Tester chaque tâche de façon ciblée puis exécuter les suites complètes applicables en fin de story. Vérifier les rapports. | Sondes puis 149 tests des six modules réussis, code 0 |
| NFR-W-008 | C1 | Réutiliser les preuves valides à contenu et environnement inchangés si la politique de livraison le permet. Contrôler les empreintes. | Copie figée ea8e047, comparaison des fichiers exécutables, mesures propres à chaque tentative |
| NFR-W-009 | C7 | Inscrire au backlog tout défaut antérieur hors périmètre. Citer son origine et sa preuve. | Aucun défaut extérieur nouveau attribué au produit pendant la qualification |
