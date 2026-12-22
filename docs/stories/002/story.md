# Story #002 : Changer de projet et reprendre son contexte

**Lot :** 1 — MVP

## Description

En tant qu’utilisateur, je veux passer d’un projet à un autre puis retrouver ma place afin de reprendre mon travail sans perdre le brouillon ni modifier le projet quitté.

## Critères d'acceptation

- [ ] Le contexte mémorise par projet au minimum le brouillon, la position, la date de revue, le filtre, l’ordre et l’élément courant lorsqu’ils existent.
- [ ] En quittant X pour Carrière puis en revenant à X, le cockpit restaure la position et le brouillon confirmés ; changer de contexte ne déplace pas le focus sans action explicite.
- [ ] Après fermeture du client et redémarrage des services, le contexte restauré reste cohérent avec les dernières données sauvegardées.
- [ ] Si le modèle ou Internet est indisponible, l’utilisateur peut consulter les données locales autorisées et restaurer le contexte.
- [ ] L’état de reprise appartient au projet et ne révèle pas les informations d’un autre contexte ; une mise à jour concurrente signale le conflit plutôt que d’écraser la version confirmée.
- [ ] La vue restaurée est présentée comme enregistrée uniquement après lecture de l’état persistant confirmé.
- [ ] Le contexte associe la vue générée, la version du modèle, la conversation et l’étape éventuelle. Si une référence devient inaccessible, restaurer uniquement les éléments encore autorisés.

## Tests automatisés

- Test unitaire : sérialisation et validation du contexte, y compris référence à un élément supprimé ou inaccessible.
- Test d’intégration : sauvegarde/restauration après redémarrage et refus d’une révision périmée.
- Test E2E : saisir un brouillon dans X, passer à Carrière, fermer et rouvrir l’UI, puis revenir à X.
- Test de régression : changer de version et révoquer un lien avant la reprise sans exposer de valeur interdite.

## Documentation

- Décrire le contenu restauré et le comportement de reprise hors ligne.
- Référence : [spécification du cockpit](../../specification/specification.md), « Retrouver sa place » ; [architecture de référence](../../reference/specification-cockpit-local.md), CTX-01 et UI-01.

## Valeur utilisateur

Le changement de projet devient réversible et ne force pas l’utilisateur à terminer ou à mémoriser le travail en cours.

## Dépendances

- [Story #046](../046/story.md) — Explorer des listes et reprendre une revue.
- [Story #038](../038/story.md) — Faire coopérer deux agents avant ma décision.
