# Tâche 048 — clôturée

Sur a9341fc avec état local, le 22 décembre, a20048 (fix_backend) et relecture indépendante favorable de r20048 (qa_statique). Les [seuils autorisés](qualite.md) s’appliquent aux diagnostics conservés. [Commandes et résultats communs](suivi.md). Aucun changement de code durant cette qualification.

B15. Les 57 sources Java correspondent à la copie 019. Sur les 55 alertes applicatives du lot actif, 46 ne se reproduisent pas sur copie. Les neuf communes concernent six champs persistés et trois getters Jackson. Voir build/validation/framework018/orm.txt et result.txt. L’usage de setInstance en désérialisation reste synthétique. Les 31 alertes JPA spécifiques à la copie sans configuration locale restent distinctes. Les tests de transitions interdites, rejet 409 sans écriture et lecture en deux requêtes pour 1, 10 et 100 liens passent. Aucun retrait justifié.

Clôture après contrôle des destinations et de l’empreinte du prompt. Fichier final [task-048-done.md](../../story/task-048-done.md).
