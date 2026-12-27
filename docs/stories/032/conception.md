# Extraire workspace

Proposition sur 7fba426 pour C1–C3 de la [story](story.md). L’ordre des critères suit les cases de la fiche.

Garder ProjectReferences.requireAccessible et ProjectRef de foundation. Déplacer le domaine projet dans workspace. Laisser au serveur la composition de GET /api/v1/projects/{projectId}/actions avec includeLinked=false et operationId stable. Extraire les services techniques partagés nécessaires sans dépendance de workspace au serveur ou à Action. Réutiliser les classes et tables avec leurs identifiants. Préserver la transition via ACTIVE et les erreurs 409, 412, 428. Revenir au câblage initial sans migration.

Le statu quo ne satisfait pas le premier critère. Préserver les parcours existants et tester au clavier les états vide, attente, succès et refus. Vérifier le [protocole](non-fonctionnel.md) avant intégration.

Préserver le groupe OpenAPI ProjectResourceApi et comparer le client régénéré.
