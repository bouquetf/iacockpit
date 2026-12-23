# Tâche 052 — clôturée

Sur a9341fc avec état local, le 22 décembre, a20052 (fix_contrat) et relecture indépendante favorable de r20052 (qa_regression). Les [seuils autorisés](qualite.md) s’appliquent aux diagnostics conservés. [Commandes et résultats communs](suivi.md). Aucun changement de code durant cette qualification.

M30. Les trois blocs définitifs du guide ont été rejoués sur deux copies fraîches, Java 21.0.8, Node 24.22.1, générateur 7.28.0 réutilisé après installation hors ligne. Première installation bloquée par EPERM puis reprise autorisée. Sur A et B, `npm.cmd --prefix web` suivi de `ci`, `run generate:api`, `run check`, `run lint`, `test`, `run build` rend douze codes 0, dont 74 tests réussis par copie. Voir build/validation/a20052/final, codes.log, compare.log, contract.log et scenarios.log. Les 35 fichiers sont identiques entre A, B et la livraison, y compris README.md non suivi. Les sept chemins applicatifs et l’origine courante sont préservés. Entrées inchangées depuis 018. Les témoins 018 recomparés sans nouvelle génération donnent deux écarts pour ProjectDTO et trois pour un serveur explicite préservé.

Réserve acceptée explicitement par l’utilisateur le 22 décembre. Le générateur signale encore la prise en charge bêta d’OpenAPI 3.1 dans les deux journaux, ligne 5. Conserver les comparaisons de contrat et de fichiers à chaque changement de générateur ou de schéma.

Clôture après contrôle des destinations et de l’empreinte du prompt. Fichier final [task-052-done.md](../../story/task-052-done.md) et [exemple](../../story/task-052-examples-done.http) sans envoi. Le changement de nom peut nécessiter de resélectionner le profil task-052 dans Run with.
