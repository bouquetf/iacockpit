# Tâche 061 — ouverte

Le contrôle ciblé de qualify (qa_statique) sur a9341fc avec modifications locales confirme la couverture du nouvel export. Dix avertissements concernent l’entité JPA AuditLog, les champs persistés, le constructeur et la classe de tests AuditLogTest. Les deux tests JDBC et rollback ont été exécutés avec succès. L’export brut n’est pas à zéro. Ces points d’entrée n’ont pas été retirés. Voir build/validation/ide014/comparison.json, build/test-results/test et le [suivi](suivi.md). Les preuves fonctionnelles de la [correction](../013/task-061.md) restent valables.
