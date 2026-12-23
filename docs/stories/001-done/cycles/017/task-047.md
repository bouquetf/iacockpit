# Tâche 047 — ouverte

Sur a9341fc, test17 (fix_backend) et testreview17 (qa_statique). `python build/validation/test017/verify.py` code 0, 98 exécutions JUnit rapprochées des alertes de 016. Les 74 déclarations non reproduites après import sur copie se répartissent en 13 classes, 44 tests, 10 tests paramétrés, trois préparations et quatre points d’entrée REST. Restent dix champs injectés, une constante utilisée dans deux cas et un retour constant attendu par le test. Témoin privé de 014 vérifié sur sources identiques, deux alertes supplémentaires puis disparition après restauration. Aucun retrait légitime identifié. Voir [suivi](suivi.md).

L’export de 23 h 47 confirme 55 avertissements applicatifs et 86 dans les tests Java. La clôture reste bloquée. Voir les [preuves de cycle](suivi.md).
