# Story #022 : Utiliser un modèle distant sur autorisation explicite

**Lot :** Extension ultérieure après le modèle local

## Description

En tant qu’utilisateur, je veux configurer un fournisseur de modèle distant avec une clé API protégée et choisir explicitement quand l’utiliser afin de bénéficier d’un modèle distant sans perdre le fonctionnement local.

## Critères d'acceptation

- [ ] Le modèle local reste disponible et aucun fournisseur distant n’est activé par défaut ; je peux configurer un fournisseur pris en charge avec une clé enregistrée dans le portefeuille.
- [ ] Avant un appel distant, le cockpit indique le fournisseur et le périmètre de contenu qui lui sera transmis ; l’appel n’a lieu que si le projet et la tâche l’autorisent explicitement.
- [ ] La clé est remise à l’adaptateur mandaté, jamais au navigateur ou à l’agent ; elle est absente des logs, erreurs et événements visibles.
- [ ] Une panne, une clé invalide ou un refus du fournisseur est présenté comme tel ; aucune bascule automatique vers un autre fournisseur ou transmission non consentie n’a lieu.
- [ ] Le choix de modèle et l’autorisation d’envoyer des données sont distincts ; retirer l’autorisation empêche les appels distants même si la clé est toujours enregistrée.
- [ ] Les opérations sont rattachées au projet et à la tâche avec métadonnées non sensibles ; le fonctionnement local reste testable sans réseau.
- [ ] Le choix du fournisseur distant ne modifie ni les droits de synchronisation ni la version des profils locaux.

## Tests automatisés

- Test unitaire : sélection de fournisseur, règle d’autorisation de sortie et absence de bascule implicite.
- Test d’intégration : clé de test utilisée uniquement par l’adaptateur autorisé, erreurs expurgées et retrait d’autorisation.
- Test E2E : exécuter une tâche locale hors réseau, puis une tâche distante après consentement explicite et vérifier le fournisseur et le contenu transmis.
- Test de régression : couper le fournisseur et vérifier que les données ne sont transmises à aucune autre destination.

## Documentation

- Documenter les fournisseurs pris en charge, les données transmises, les droits de sortie réseau, la rotation de clé et le comportement de panne.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), modèle distant listé parmi les connecteurs optionnels et principe d’absence de repli implicite.

## Valeur utilisateur

L’utilisateur peut ajouter une capacité distante sans perdre la maîtrise du fournisseur, des données transmises ni de la continuité locale.

## Dépendances

- [Story #034](../034-done/story.md) — Dialoguer avec un modèle local sans sortie implicite.
- [Story #021](../021/story.md) — Gérer les secrets d’intégration dans un portefeuille local.
