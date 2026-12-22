# 053 — Reprise d’une liaison

Sur a9341fc avec travail local. Mission link (fix_interface), contrôle inc53 (qa_increment). Modifications de web/src/components/ActionForm.tsx, web/tests/action-form.test.tsx et web/tests/e2e/ui.test.ts. La clé reste disponible dans le formulaire tant que l’action, le projet cible et la révision restent identiques. La confirmation libère cette clé. Une nouvelle cible ou révision crée une nouvelle intention.

Sur une copie instrumentée, `powershell.exe -NoProfile -File web/scripts/validate-ui.ps1` avec scénario ciblé a donné 1 avant correction (204 perdu puis 412 avec une autre clé), puis 0 après (204 puis 204, même clé et révision). Vérification à 320 px au clavier. Le responsable a constaté par comptage SQL sur base jetable une seule liaison et un seul audit LINK_ADDED. Ce comptage est propre à la sonde, la suite standard vérifie l’unicité et la révision. Rapports sous build/validation/link010/build/validation dans iac-ui-1b533e4a24c7 et iac-ui-6d184df57ec3.

Vitest ciblé sur action-form.test.tsx 12/12. Contrôles web partagés avec la tâche 054. Avant clôture, vérifier la relecture, le rapport Chromium commun et la preuve du profil.

## Reprise ciblée

La relecture r53 (qa_navigation) distingue le retour du focus d’une confirmation. Mission link2 (fix_interface) sur les trois fichiers précédents et ProjectDetail.tsx pour garder une zone de statut après fermeture du formulaire. Aucune annonce pendant la réponse perdue. Effacement au prochain brouillon ou changement de contexte. Le test ciblé échoue avant l’ajout puis réussit (13/13). Avis favorables inc53b et r53b. Les quatre fichiers n’ont pas de diagnostic à la volée après cette reprise.

Le parcours final au clavier passe dans iac-ui-282ca518eee5. L’exécution complète révèle une collision de données avec le scénario de reprise de création. La suite reste en échec. La correction doit donner aux deux scénarios des noms indépendants sans affaiblir la sélection accessible.
