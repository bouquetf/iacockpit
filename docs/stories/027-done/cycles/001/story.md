# Story #027 : Décider sur des preuves complètes liées au candidat

**Lot :** Infrastructure projet CI/CD locale

## Description

En tant que relecteur, je veux consulter les preuves de validation de la révision combinée pour identifier une incompatibilité avant intégration.

## Critères d'acceptation

- [ ] Le numéro de build Jenkins, la version du pipeline de confiance et les SHA sont liés au manifeste. Archiver les rapports expurgés, y compris sur échec. La promotion exige un verdict complet du même build.
- [ ] Lorsque la cible est définie, tester le candidat combiné et indiquer les deux parents et le SHA réellement testé. Un conflit rend le candidat non déployable.
- [ ] Playwright et axe vérifient les parcours sur le livrable isolé. Les seuils non fonctionnels et inspections applicables sont reliés au contenu testé.
- [ ] Le manifeste local associe critère, commande, résultat, rapport, empreinte, versions et durée. Une preuve absente ou périmée interdit le statut déployable.
- [ ] Les rapports sont consultables sans secret même après un échec. La synthèse distingue échec, blocage et non-applicabilité justifiée.
- [ ] Vérifier automatiquement cycles et dépendances interdites entre modules, ainsi que l’absence de contournement de la passerelle. Exiger les inspections applicables ou une équivalence validée pour le même SHA.

- [ ] Appliquer la politique de validation active au candidat combiné. Après activation de [#056](../../../056-done/story.md), tracer la référence et les régressions. Vérifier la couverture même sans hook local. Le suivi [#059](../../../059/story.md) intervient après intégration.

## Tests automatisés

- Simuler un commit sans contrôle local et une régression apparue à la combinaison. Vérifier le refus de promotion indépendamment du dernier bilan SonarQube.

- Présenter le rapport vert d’un autre build Jenkins et vérifier le refus de promotion.
- Test unitaire pour rejeter une preuve d’une autre révision.
- Test d’intégration pour tester deux modifications compatibles séparément mais incompatibles ensemble.
- Test E2E pour vérifier la consultation d’une trace d’échec et du rapport corrigé.
- Test de régression : introduire une dépendance interdite puis une preuve obsolète et vérifier deux refus de promotion.

## Documentation

Lecture du manifeste et méthode de vérification des preuves IDE et UI. Voir la [spécification CI/CD](../../../../specification/ci-cd-locale.md).

## Valeur utilisateur

Je peux examiner les risques réels du résultat à intégrer.

## Dépendances

- [Story #026](../../../026-done/story.md) — Vérifier le code et les contrats sur une copie propre.
- [Story #031](../../../031-done/story.md) — Partager les contrôles d’accès et de révision.
