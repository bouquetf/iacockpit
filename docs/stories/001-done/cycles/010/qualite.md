# Seuils et conception du cycle 010

Sur la base de la [story initiale](../../story.md), les missions ready et strategy ont examiné les prompts, les manifestes et les moyens disponibles en lecture seule. La reprise conserve les six critères historiques et [l’architecture du lot 1](../../../../architecture/architecture-lot-1.md). La migration multi-modules relève du prochain cadrage.

| Tâche | Parcours et limite à éprouver | Preuve obligatoire |
| --- | --- | --- |
| 040 | Couvrir les chemins initiaux et le delta. Détecter puis retirer erreur et avertissement faible sur copie. | XML Inspect Code, SDK, profil, plugins, indexation et portée. |
| 051 | C4, révision 12, quatre commandes. Refuser les guillemets internes sans modifier objet, lien ni journal. | Tests REST 400, 428, 412 et succès, puis build Java 21. |
| 052 | Vérifier le contrat embarqué et celui du serveur isolé. Garder l’origine courante. | Inventaire des 34 fichiers, deux générations et variation volontaire sur copie. |
| 053 | C5 et C6, réponse 204 perdue après écriture. Réutiliser la clé et la révision pour la même intention uniquement. | Test du composant et navigateur à 320 px, confirmation accessible, une seule liaison et un audit. |
| 054 | C1 à C3, états et identifiants visibles après recharge et resélection. | Playwright sur pile isolée et contre-exemples de masquage et d’état altéré. |
| 055 | C2 et C3, lien principal refusé sans effet et indépendance état et planification. | ActionService réel et collaborateurs simulés sans Quarkus. |

Conserver les contrats existants et la base utilisateur. Pas de migration ni de modification des références visuelles. Sérialiser les builds partageant des sorties. Les contrôles web incluent TypeScript, lint, Vitest et build. Les vérifications Java incluent compilation et Checkstyle. Contrôler les diagnostics IDE sur l’état final et exiger les relectures avant clôture. Un test local vert ne remplace pas l’inspection complète.
