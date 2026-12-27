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
- [ ] Vérifier automatiquement cycles et dépendances interdites entre modules, ainsi que l’absence de contournement de la passerelle. Vérifier sur le même SHA compilation, typage et lint. Recommander une inspection IDE ou une analyse équivalente.

- [ ] Appliquer la politique de validation active au candidat combiné. Après activation de [#056](../056-done/story.md), tracer la référence et les régressions. Vérifier la couverture même sans hook local. Le suivi [#059](../059/story.md) intervient après intégration.

- NFR: NFR-A-001 NFR-A-002 NFR-A-003 NFR-A-004 NFR-A-005 NFR-A-011 NFR-E-001 NFR-E-005 NFR-E-006 NFR-E-007 NFR-S-001 NFR-S-002 NFR-S-003 NFR-S-004 NFR-S-006 NFR-S-007 NFR-R-001 NFR-R-002 NFR-R-003 NFR-R-004 NFR-R-005 NFR-Q-001 NFR-Q-006 NFR-Q-007 NFR-Q-009 NFR-C-002 NFR-C-003 NFR-C-006 NFR-C-007 NFR-C-008 NFR-C-010 NFR-C-011 NFR-W-001 NFR-W-002 NFR-W-003 NFR-W-004 NFR-W-005 NFR-W-007 NFR-W-008 NFR-W-009
- Appliquer les [décisions transversales](../../specification/exigences-non-fonctionnelles.md) aux preuves CI, à l’éditeur modifié et à la revue. Les recommandations ne conditionnent pas la promotion.

## Tests automatisés

- Simuler un commit sans contrôle local et une erreur bloquante apparue à la combinaison. Vérifier le refus de promotion indépendamment du dernier bilan SonarQube.

- Présenter le rapport vert d’un autre build Jenkins et vérifier le refus de promotion.
- Test unitaire pour rejeter une preuve d’une autre révision.
- Test d’intégration pour tester deux modifications compatibles séparément mais incompatibles ensemble.
- Test E2E pour vérifier la consultation d’une trace d’échec et du rapport corrigé.
- Test de régression : introduire une dépendance interdite puis une preuve obsolète et vérifier deux refus de promotion.

## Documentation

Lecture du manifeste et méthode de vérification des preuves IDE et UI. Voir la [spécification CI/CD](../../specification/ci-cd-locale.md).

## Valeur utilisateur

Je peux examiner les risques réels du résultat à intégrer.

## Dépendances

- [Story #026](../026-done/story.md) — Vérifier le code et les contrats sur une copie propre.
- [Story #031](../031-done/story.md) — Partager les contrôles d’accès et de révision.
