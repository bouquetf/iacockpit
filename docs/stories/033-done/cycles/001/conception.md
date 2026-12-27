# Extraire les actions historiques

Proposition sur 7fba426 pour C1–C3 de la [story](story.md). L’ordre des critères suit les cases de la fiche.

Garder les services transversaux derrière les contrats partagés et isoler le domaine et les routes dans le module historique. Réutiliser ProjectReferences de foundation. Réserver la route transverse projet/actions au serveur. Coordonner avec #032 le déplacement unique des services partagés et le graphe Gradle. Conserver noms de packages, clés, journal, contrat v1 et schéma. Revenir à l’assemblage initial sans seconde table.

Le statu quo ne satisfait pas le premier critère. Préserver les parcours existants et tester au clavier les états vide, attente, succès et refus. Vérifier le [protocole](non-fonctionnel.md) avant intégration.

Tester les refus identiques côté action et projet, y compris au rejeu après révocation. Préserver les lectures groupées.
