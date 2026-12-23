# Tâche 047 — ouverte

Sur a9341fc, junit18 (fix_backend) et r47 (qa_statique), du 21 décembre 23 h 57 au 22 décembre 00 h 01. `python -B build/validation/junit018/compare.py` code 0. Les 88 empreintes du rapport sont vérifiées. Les 13 suites et 98 exécutions JUnit de 017 concordent avec les résultats antérieurs par nom et multiplicité. Aucun échec, aucune omission. Aucun changement de code.

Sur les 86 avertissements de tests du lot actif 017, 74 sont dans .xml sans identifiant de règle, absents sur la copie main017. Ils portent sur 13 classes, 44 méthodes de test, dix méthodes paramétrées, trois préparations et quatre déclarations REST. Les 11 diagnostics de unused.xml et celui de SameReturnValue.xml sont communs. Les paramètres et la détection effective des points d’entrée ne sont pas prouvés par les métadonnées des inspections. Relecture défavorable à la clôture. Les 31 fichiers Java signalés sont vierges à la volée dans ide017/java.json. Aucun abaissement du seuil.
