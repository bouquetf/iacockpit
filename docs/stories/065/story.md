# Story #065 : Promouvoir une version stable vers mon instance personnelle

**Lot :** 1 - Première utilisation personnelle

## Description

En tant qu’utilisateur, je veux choisir quand installer une version intégrée du cockpit sur mon poste et retrouver mes données si la mise à jour échoue.

## Critères d’acceptation

- [ ] Un outil local distinct de Jenkins présente la version active, le SHA intégré de `master` choisi, le build de confiance, l’empreinte du paquet et les migrations prévues. Vérifier les preuves complètes pour ce SHA exact. Si le SHA a changé après rebase ou squash, obtenir un nouveau build validé avant installation.
- [ ] Exiger une confirmation spécifique pour cette version et cette empreinte. Refuser un paquet modifié, des preuves périmées ou une autorisation réutilisée. Ni un build vert, ni une fusion, ni une approbation de PR ne déclenchent l’installation.
- [ ] Installer le paquet vérifié sans le reconstruire. L’instance PERSONNEL reste locale, avec ses propres ports, réseaux, base, volumes et droits. Jenkins et TEST ne disposent d’aucun accès à ses données, secrets ou sauvegardes.
- [ ] À la première installation, initialiser une base vide. Pour une mise à jour, suspendre les écritures, vérifier une sauvegarde fraîche avec #064 et conserver le paquet précédent. Tester les migrations sur une copie locale isolée avant de basculer.
- [ ] Contrôler santé, version et lecture des données avant de rouvrir les écritures. En cas d’échec ou d’interruption, conserver ou rétablir ensemble l’ancienne version et ses données compatibles, y compris si la migration est irréversible. Signaler toute reprise incomplète et maintenir les écritures bloquées.
- [ ] Afficher localement la version réellement active, la décision et le résultat. Une relance ne répète pas la migration. Après réouverture, avertir de toute perte possible et exiger une nouvelle décision avant une restauration qui écraserait des saisies.

## Tests automatisés

- Test unitaire : refuser un SHA de branche non intégré, une empreinte différente et une confirmation liée à une autre version.
- Test d’intégration : simuler une migration irréversible suivie d’une panne, vérifier la reprise et l’absence d’accès depuis CI et TEST.
- Test E2E : sur une instance personnelle simulée avec données synthétiques, installer, refuser puis accepter une mise à jour, redémarrer et vérifier les données après succès et après échec.

## Documentation

- Décrire première installation, promotion, diagnostic et retour arrière dans le guide de la story. Distinguer l’[approbation de fusion](../../guides/workflow.md#validation-jenkins-avant-fusion) de la décision locale et rappeler le périmètre de la [CI/CD](../../specification/ci-cd-locale.md).

## Valeur utilisateur

Je peux continuer à utiliser une version stable pendant les essais des branches et choisir quand adopter une évolution.

## Dépendances

- [Story #029](../029/story.md) — Vérifier que la reprise et la purge des essais préservent l’instance personnelle.
- [Story #064](../064-done/story.md) — Disposer d’une sauvegarde restaurée et contrôlée avant migration.
