# Story #026 : Gérer les secrets d’intégration dans un portefeuille local

**Lot :** Fondation transverse, à livrer avant les intégrations authentifiées

## Description

En tant qu’utilisateur unique, je veux enregistrer et gérer les mots de passe, clés API et jetons nécessaires aux intégrations afin que les services autorisés puissent s’authentifier sans exposer ces secrets dans le cockpit ou les journaux.

## Critères d'acceptation

- [ ] Je peux ajouter, identifier, remplacer et révoquer un secret ; l’interface affiche son fournisseur, son usage et son état, mais ne révèle plus sa valeur après enregistrement.
- [ ] Les secrets sont stockés sous une forme protégée au repos, séparément des réglages ordinaires ; la technologie et le mécanisme de déverrouillage sont choisis pour l’instance locale mono-utilisateur sans imposer de comptes multiutilisateurs.
- [ ] Seul un adaptateur enregistré et autorisé peut utiliser un secret pour le fournisseur et le projet concernés ; la passerelle n’en remet pas la valeur à un agent ou au navigateur.
- [ ] Les journaux, erreurs, événements, exports de configuration et réponses API ne contiennent ni valeur secrète ni fragment permettant de la reconstituer.
- [ ] Après remplacement ou révocation, les nouvelles opérations utilisent la version autorisée ou échouent visiblement ; aucune réutilisation silencieuse de l’ancien secret n’est possible.
- [ ] La sauvegarde et la restauration n’exposent pas les secrets : soit leur protection est préservée de bout en bout, soit ils doivent être réintroduits avant réactivation des connecteurs.
- [ ] Les opérations d’ajout, de remplacement, d’usage et de révocation laissent une trace d’audit qui ne contient que les métadonnées nécessaires.

## Tests automatisés

- Test unitaire : masquage, révocation, validation des associations fournisseur/projet et absence de valeur dans les représentations.
- Test d’intégration : persistance protégée, accès réservé à l’adaptateur, rotation, révocation et restauration sûre.
- Test E2E : ajouter une clé de test, l’utiliser par un connecteur simulé, inspecter les réponses/journaux expurgés puis la révoquer.

## Documentation

- Ajouter une procédure de saisie, rotation, révocation, sauvegarde et récupération des identifiants ; indiquer la technologie de protection retenue lors de la mise en œuvre.
- Référence : [spécification du cockpit](../../specification/specification.md), « Contraintes » ; [architecture de référence](../../reference/specification-cockpit-local.md), contrôle des connecteurs et des identifiants.

## Valeur utilisateur

Les intégrations peuvent s’authentifier sans transformer les secrets en contenu métier, en contexte d’agent ou en données de journal.

## Dépendances

- Story #007 — persistance et procédure de restauration locales.
- Cette story ne nécessite pas d’intégration externe active ; elle constitue un prérequis aux stories qui référencent le portefeuille.