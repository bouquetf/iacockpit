# Dialoguer hors ligne

Proposition sur 7fba426 pour C1–C3 de la [story](story.md). L’ordre des critères suit les cases de la fiche.

Route protégée POST /api/v1/local-chat dans le serveur. Le client transmet le message, sans URL ni choix de fournisseur. Un seul adaptateur Quarkus REST Client joint le runner local configuré, sans redirection ou téléchargement. Modèle préchargé configurable, essai avec qwen3-coder. Borner taille et délais. Répondre par texte ou indisponibilité explicite, sans persistance des échanges. Afficher une attente, empêcher le double envoi, conserver le brouillon en erreur et laisser les autres pages utilisables. Désactiver l’adaptateur indépendamment des lectures.

Le statu quo ne satisfait pas le premier critère. Préserver les parcours existants et tester au clavier les états vide, attente, succès et refus. Vérifier le [protocole](non-fonctionnel.md) avant intégration.

Relever le backend et la mémoire du runner par diagnostics locaux corrélés à la fenêtre de charge, distinguer pic global et mesure individuelle. Une configuration seule ne suffit pas.
