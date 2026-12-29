# Tâche #007 - Story #070 : Fiabiliser le focus après perte de la réponse de liaison

## Objectif

C4 et C5. À 320 × 800, rendre l’erreur perceptible au clavier, conserver la cible et permettre la reprise de la liaison sans double modification.

## Contexte
- Constats : B10
- [Fiche B10](../validation/2026-12-28-2047-9a7b13e/B10.md) du [dossier](../validation/2026-12-28-2047-9a7b13e/index.md), base 9a7b13e6 avec modifications locales.
- Aligné sur `ActionForm` et le parcours Playwright `retry a lost project link response by keyboard at 320px`.
- Nécessaire pour : Tâche #004
- Dépend de : Aucune
- Responsable : fix_accessibilite
- Relecteur : qa_accessibilite
- Priorité : P1
- NFR: NFR-C-006 NFR-C-007 NFR-C-008
- Lire [story](../story.md), [conception](../conception.md), [contrôles](../qualite.md) et [protocole](../non-fonctionnel.md).

## Prompt

Les deux cycles et la reprise de #004 sont consommés. Attendre un nouveau mandat avant toute modification ou exécution. Appliquer AGENTS.md et CONTRIBUTING.md, JDK 25. Code, commentaires, tests et messages de commit en anglais. Préserver les travaux existants. Aucun commit, publication, déploiement personnel ou renommage par l’auteur.

Distinguer le défaut éventuel du composant d’un problème de synchronisation du test. L’échec sur le paquet a0512622 et l’alerte présente avec un bouton actif sur 0e011fff sont des observations distinctes. La charge et une duplication ne sont pas établies. Reproduire et isoler la cause avant de corriger uniquement le mécanisme démontré. Garder les assertions, les références visuelles et l’identité des cas. Aucun délai aveugle, focus forcé par le test ou rejeu sélectif pour effacer un échec.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| `web/tests/e2e/ui.test.ts` | Instrumenter le cas existant si nécessaire | Observer la première réponse et le focus avant l’assertion. |
| `web/src/components/ActionForm.tsx` | Examiner et corriger si justifié | Coordonner le montage de l’alerte et le transfert du focus. |
| `web/tests/action-form.test.tsx` | Compléter selon la cause | Caractériser erreur, reprise identique et succès direct. |

### Signatures / Structures

Suivre `linkMutation.mutate(linkTargetId)`, `handleMutationError`, `error`, `alertRef` et le `useLayoutEffect` dépendant de `mutation.isError` et `linkMutation.isError`. Examiner l’ordre du rendu conditionnel et des notifications. Préserver `lastLink.current`, `apiV1ActionsIdProjectLinksPost` et `onSuccess('link')`. Ne pas changer le contrat de liaison.

### Tests à implémenter

- NFR-C-006 et 008. Chromium Playwright 1.66.1, données synthétiques. Ouvrir « Edit Review », puis « Link to another project ». Choisir « Select Target Project » par Tab et flèche, atteindre « Confirm Link » par Tab et valider par Entrée. Après `route.fetch()`, constater le premier 204 et perdre la réponse côté client. Avant l’assertion de focus, relever statut intercepté, élément actif, montage de l’alerte et ordre des transitions de mutation. Garder un diagnostic expurgé lisible hors ligne par tentative et empreinte, sans valeur de clé.
- Reproduire le cas rouge puis vert avec l’ordre observé. Exiger le focus sur l’alerte, la sélection conservée, aucun message de succès ni retour prématuré à « Create New Action ». Contrôler également le succès direct sans déplacement parasite du focus.
- Revenir à « Confirm Link » au clavier et réessayer par Entrée. Vérifier exactement deux demandes identiques, même cible, même clé non vide et même `If-Match`. Attendre 204, disparition de l’alerte, statut « Action linked to the selected project. » et focus sur « Create New Action ». Après actualisation, vérifier une seule occurrence dans le projet cible et une seule révision supplémentaire.
- NFR-C-007. Conserver le refus de qualification et de promotion sur échec ou preuve absente. Le parcours du paquet exact sera contrôlé en #004, sans addition de résultats entre paquets.

### Critère de fin - tests verts (obligatoire)

Depuis la racine, suivre le [plan local](../../../guides/validation-locale.md) du futur candidat. Utiliser uniquement des données synthétiques et la pile jetable du dépôt. Réserver la qualification complète à #004 après revue indépendante et réservation valide.

Avec Node et les dépendances verrouillées du projet, lancer `npm.cmd --prefix web run check`, `npm.cmd --prefix web run lint` et `npm.cmd --prefix web test`. Comparer les diagnostics web de la base et du candidat sur le périmètre touché. Consigner l’ordre des événements, le focus et la révision. Vitest ne couvre pas le parcours Chromium. Le vérifier sur la pile isolée selon le plan, puis dans #004 par `python -B -m unittest ci.test_qualification` et la mesure concurrente réservée.

Exiger aussi `python -B tools/workflow.py --story 070`. Codes 0, aucune régression, aucun test supprimé, désactivé ou affaibli. Appliquer `errors-v1` aux erreurs nouvelles ou aggravées, consigner séparément les avertissements. Joindre au reçu la révision, les commandes, les résultats positifs et négatifs par NFR et les limites. Livrer toute correction avec sa régression avant et après. Une preuve requise absente maintient la tâche ouverte. Seul le coordinateur renomme en `task-007-done.md` après validation et relecture indépendante.

### Documentation

Expliquer comment reconnaître la perte de réponse et réessayer au clavier. Limiter la conclusion aux conditions vérifiées. Transmettre les résultats et limites à `story-docs` après GO. Aucun nouveau contrat HTTP.
