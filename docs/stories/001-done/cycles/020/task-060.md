# Tâche 060 — clôturée

Sur a9341fc avec état local, le 22 décembre, a20060 (fix_backend) et relecture indépendante favorable de r20060 (qa_securite). Les [seuils autorisés](qualite.md) s’appliquent aux diagnostics conservés. [Commandes et résultats communs](suivi.md). Aucun changement de code durant cette qualification.

M36. Le [contrôle 012](../012/task-060.md) montre l’écoute générale initiale dans le conteneur isolé, puis 127.0.0.1:55501 sur l’hôte Windows sans surcharge host. LocalBindingTest passe. Les deux alertes JUnit actives ne se reproduisent pas en 019. Les six rendus en mémoire de `docker compose -p a20060 -f - config --format json` avec et sans l’extension compose.ui.yaml sont conformes, code 0, build/validation/a20060/ports.json. Le contrôle rejette les deux variantes de publication générale, acceptées syntaxiquement par Compose. Aucune exposition pendant le test. La pile UI sans port publié répond en interne aux 37 parcours. Une surcharge explicite de la valeur par défaut reste possible.

Clôture après contrôle des destinations et de l’empreinte du prompt. Fichier final [task-060-done.md](../../story/task-060-done.md).
