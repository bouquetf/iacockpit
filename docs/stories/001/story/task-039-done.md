# Tâche #039 - Story #001 : Recalculer les cibles après transfert concurrent et 412

## Objectif
Depuis un contexte secondaire, laisser choisir une cible valide après relecture de l’action transférée, sans perdre la saisie.

## Contexte
- Story #001 : [Projets et actions](../story.md), critère 3.
- Constats : M19
- Fiche : [M19](../validation/2026-12-20-1719-494158b/M19.md) — P3
- Responsable : fix_interface
- Relecteur : qa_navigation
- Dépend de : Aucune
- Complément de [027](task-027-done.md). Le parcours initial reste couvert. La nouvelle preuve du cycle 007 concerne le changement de principal après 412.

## Prompt
Caractériser d’abord le cas avec un client simulé. ActionForm.tsx:37-39,90 reprend la révision et l’état relus, mais la ligne 65 conserve le principal initial. Le test action-form.test.tsx:127 change la liste des projets. Ici la liste reste identique. Ce scénario combiné n’a pas encore été exécuté dans le navigateur. Si infirmé, restituer les preuves sans changement produit. Sinon, corriger le calcul des options, la sélection et la garde à la soumission sans modifier l’API.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/src/components/ActionForm.tsx:37-39,65-67,90,137-146 | Adapter | Utiliser le principal confirmé après conflit et effacer la cible devenue invalide. |
| web/src/components/ProjectDetail.tsx:55,139-145 | Vérifier | Conserver le contexte, l’identité et le brouillon. |
| web/tests/action-form.test.tsx et web/tests/e2e/ui.test.ts | Compléter | Tester le transfert avec doublure puis sur stockage isolé. |

### Signatures / Structures
Comparer ProjectDTO.id au contexte projectId et au primaryProjectId du dernier ActionDTO confirmé pour le même UUID. Avant conflit garder la base de 027. Utiliser actionApi.apiV1ActionsIdGet après 412 sans corps exploitable, puis actionApi.apiV1ActionsIdProjectLinksPost avec la révision confirmée sur nouvelle décision explicite. Maintenir les protections serveur d’ActionService.java:121-145,212-218.

### Tests à implémenter
- [ ] Créer A, B, C et une action de A liée à B. Depuis B, modifier le titre sans enregistrer et choisir C. Transférer le principal vers C par PATCH dans une autre session avec ETag courant et clé neuve. Confirmer le lien initial, attendre 412 puis GET du même UUID. Vérifier que B et C sont exclus, A disponible, sélection vide et confirmation impossible. Aucune seconde commande vers C, même par Entrée. Titre saisi conservé.
- [ ] À 320 px parcourir par Tab, Maj+Tab, flèches et Entrée sans focus forcé. Vérifier annonce et focus après conflit, annuler le panneau, retrouver le déclencheur et le brouillon sans écriture. Rouvrir, choisir A explicitement, vérifier un seul POST vers A avec la nouvelle révision et réponse 204. Après rechargement retrouver une seule occurrence du même UUID dans A, B et C, principal C et titre persistant inchangé.
- [ ] Préserver les scénarios sans conflit de 027, refus 403, liste indisponible, relecture en échec et changement de projet avec brouillon. Aucune écriture automatique.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec dépendances du verrou et pile Compose isolée du dépôt :

```powershell
npm.cmd --prefix web test
npm.cmd --prefix web run check
npm.cmd --prefix web run lint
powershell.exe -NoProfile -File web/scripts/validate-ui.ps1
```

Exiger codes 0, aucune régression ni suppression ou désactivation de test. Joindre trace clavier, requêtes observées sans clés et UUID après rechargement. Renommer en task-039-done.md uniquement après validation et relecture indépendante.

### Documentation
Décrire dans docs/guides/gestion-projets-actions.md la nouvelle sélection après conflit et le retour au brouillon.

Aucune modification de contrat. Utiliser les requêtes de préparation du parcours Playwright isolé.
