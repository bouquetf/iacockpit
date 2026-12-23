# Story #026 : Vérifier le code et les contrats sur une copie propre

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que mainteneur, je veux isoler chaque build pour reproduire les résultats sans dépendre des fichiers locaux.

## Critères d'acceptation

- [ ] Le pipeline Jenkins de confiance s’exécute sur un agent dédié dans un environnement de build jetable. Le code soumis ne peut modifier le pipeline ni accéder aux identifiants de l’agent, au contrôleur ou au socket Docker hôte.
- [ ] La copie reprend uniquement le SHA demandé, les outils verrouillés et la configuration autorisée. Un fichier témoin non suivi du poste reste absent.
- [ ] Les contrôles rapides précèdent les tests Java et web, les migrations sur PostgreSQL jetable, la vérification OpenAPI et le packaging. Chaque étape expose résultat et durée.
- [ ] Un test rouge, un warning obligatoire ou un contrôle indisponible bloque la suite dépendante. Les diagnostics sont consultables après nettoyage.
- [ ] Le paquet testé porte une empreinte et le SHA. Les secrets, services personnels et données des autres essais sont inaccessibles.
- [ ] Le wrapper racine vérifie tous les modules Gradle et le client npm. Le retour ciblé identifie le module fautif et ses consommateurs sans dispenser du build complet.

## Tests automatisés

- Soumettre un Jenkinsfile témoin et un fichier non suivi. Vérifier que seul le pipeline de confiance agit sur le SHA fixé, même après déplacement de la branche.
- Test unitaire pour vérifier le calcul du statut et le traitement des étapes ignorées.
- Test d’intégration pour injecter un défaut de compilation, puis une rupture du contrat client.
- Test E2E pour relancer le même SHA depuis deux espaces propres et comparer les résultats.
- Test de régression : casser le contrat d’une bibliothèque et constater l’échec du consommateur avant packaging sur copie propre.

## Documentation

Prérequis, versions, commandes, diagnostics et reproduction locale. Voir la [spécification CI/CD](../../specification/ci-cd-locale.md).

## Valeur utilisateur

Je peux distinguer un défaut du code d’un problème du poste.

## Dépendances

- [Story #025](../025-done/story.md) — Déclencher une vérification locale par révision.
- [Story #030](../030-done/story.md) — Construire le serveur depuis un projet Gradle multi-modules.
