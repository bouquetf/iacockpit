# Story #028 : Déployer automatiquement le livrable validé en test

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que développeur, je veux retrouver automatiquement une version consultable de ma branche après validation.

## Critères d'acceptation

- [ ] Identifier clairement TEST sur la page de suivi et dans l’instance de branche. Depuis le lien de la tentative, retrouver la révision testée et ses rapports. Le déploiement ne fusionne aucune PR et ne met jamais à jour l’instance personnelle.

- [ ] Le pipeline Jenkins déclenche un déploiement de test hors du cluster CI, par un mécanisme dédié. Aucun volume ni réseau du contrôleur ou des agents ne sert à héberger l’application.
- [ ] Le succès complet déclenche sans action humaine le déploiement du paquet identifié par son empreinte, sans reconstruction. Un statut incomplet ne le déclenche jamais.
- [ ] L’instance n’est exposée que localement avec données synthétiques, base et ports distincts. La page de suivi indique URL, tentative et SHA.
- [ ] La bascule exige santé, version et parcours de fumée valides. Une tentative défaillante préserve la version saine et signale le défaut.
- [ ] Un résultat ancien arrivé en retard ne remplace jamais la version récente. Deux branches simultanées ne partagent pas leurs données.
- [ ] Le manifeste identifie chaque composant déployable et son empreinte. Déployer uniquement les composants présents au lot courant, sans reconstruction. Aucune fusion ni publication externe.
- [ ] Un succès rejoué ne crée aucune seconde instance. Recontrôler le SHA attendu au moment de la bascule. Cette automatisation reste limitée au test local et ne vaut jamais accord de livraison.

## Tests automatisés

- Rejouer le même succès puis terminer deux validations dans le désordre. Vérifier une seule bascule vers le dernier paquet admissible sans reconstruction.

- Arrêter Jenkins après bascule et vérifier que l’instance de recette demeure saine et que son empreinte correspond au paquet archivé.
- Test unitaire pour simuler des fins de jobs dans le désordre.
- Test d’intégration pour vérifier la conservation de la version saine après échec de démarrage.
- Test E2E pour déployer deux branches, suivre les liens TEST et retrouver le SHA, les rapports et les données propres à chaque tentative.
- Test de régression : rendre un composant indisponible et vérifier que toutes les empreintes de l’instance saine restent inchangées.

## Documentation

Accès aux instances de test, vérification de version et reprise sur incident. Voir la [spécification CI/CD](../../../../specification/ci-cd-locale.md).

## Valeur utilisateur

Je peux essayer le résultat sans perturber mon espace de travail.

## Dépendances

- [Story #027](../../../027-done/story.md) — Décider sur des preuves complètes liées au candidat.
