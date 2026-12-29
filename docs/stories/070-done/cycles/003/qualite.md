# Contrôles de la story #070

Base 9a7b13e, #028 intégrée. Numéros des critères selon [la fiche](../../story.md). Avis de préparation dans le [registre](../../preparation/missions.json). Le [plan local](../../../../guides/validation-locale.md) couvre application, qualité et suivi. Demande privée build/070/demande.json et sortie plan.log, sans réemploi. Le calcul ne constitue pas un verdict.

| Critère | Nominal | Défaut à injecter | Preuve obligatoire |
|---|---|---|---|
| C1 | Deux jobs après deux applications | Ancien job ou Jenkinsfile candidat | Inventaire et définition de confiance |
| C2 | Importer A, B et master | Origine, branche, SHA ou rôle erronés | État du clone, file et absence d’allocation |
| C3 | Source et combinaison, reprise liée | Perte de réponse, conflit, déplacement de cible seul | Registre au redémarrage, intervalles, invalidation |
| C4 | Étapes réelles de bout en bout | Test rouge et sonde | Graphe, console, motif, rapports et budgets |
| C5 | TEST après promotion approuvée | Preuve omise ou remplacée, panne, secret témoin | Manifestes, empreintes, diagnostic hors ligne et dernière instance saine |
| C6 | Intégration avec changement de SHA | Réutilisation du succès de branche | Nouvelle archive identifiée par SHA et empreinte |

Les tests unitaires Python, les contrôles de workflow et l’examen des changements sont indépendants de Jenkins. Les tests de cluster et de construction utilisent une pile jetable, des ports dynamiques hors 8080, 15432 et 18080, les images épinglées et des dépôts synthétiques. Aucun accès aux volumes personnels. Vérifier les dépendances des étapes Jenkins avant le test réel. Java 25 pour Gradle, Node et navigateur verrouillés dans le runner. Mesurer aussi la suite complète, le contrat et l’accessibilité du paquet témoin. Une indisponibilité externe laisse la preuve ouverte. Aucun déploiement personnel.

Conserver les protections de #027 et #028. Sur échec de suivi Windows, ne pas promouvoir de résultat partiel. Sur nouvelle intermittence de focus à 320 px documenter l’élément actif et le montage de l’alerte si disponibles. Le diagnostic historique de #063 ne couvre pas ce routage.
