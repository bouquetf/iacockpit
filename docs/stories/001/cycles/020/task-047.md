# Tâche 047 — clôturée

Sur a9341fc avec état local, le 22 décembre, a20047 (fix_backend) et relecture indépendante favorable de r20047 (qa_statique). Les [seuils autorisés](qualite.md) s’appliquent aux diagnostics conservés. [Commandes et résultats communs](suivi.md). Aucun changement de code durant cette qualification.

B14. Les huit diagnostics initiaux ont disparu. Sur les 81 alertes de tests du lot actif 018, 69 ne se reproduisent pas dans la copie indexée 019. Les 12 communes portent sur dix champs injectés par Quarkus, une constante utilisée deux fois via CsvSource et le retour fixe d’une ressource de test après contrôle des droits. Les 98 exécutions du build et les assertions de rejeu, de refus et d’intégrité confirment les usages. Voir [comparaison](../019/task-047.md) et build/validation/build020-results. L’écart entre moteurs reste inexpliqué. Le diagnostic complémentaire à type constant reste facultatif.

Clôture après contrôle des destinations et de l’empreinte du prompt. Fichier final [task-047-done.md](../../story/task-047-done.md).
