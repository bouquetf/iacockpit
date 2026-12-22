# Tâche 047 — ouverte

Sur a9341fc, usage (fix_backend), qjava (qa_increment) et usagereview (qa_statique). Les huit alertes initiales ne se reproduisent plus. 98 tests dans 13 suites sans omission. Les 49 méthodes de test examinées correspondent à 79 exécutions JUnit. Les assertions sur les refus et l’annulation de transaction sont conservées.

Les deux inspections sur copie Gradle importée renvoient 0. Le témoin privé unusedProbeForInspection ajouté sur copie à la ligne 920 de ActionResourceTest déclenche unused et SameReturnValue. Ces deux alertes disparaissent après restauration. Les 18 fichiers de test et le profil correspondent au projet. Voir build/validation/usage014/junit.json, hashes.json, negative.json et restored.json, `python build/validation/usage014/verify.py` code 0.

Sur les 79 avertissements des tests Java dans l’export interactif, 67 ne se reproduisent pas après import isolé. Dix champs injectés, une constante d’énumération utilisée par deux cas et un retour constant restent signalés. Aucun test retiré, aucune affectation artificielle ni exclusion introduite. Le seuil brut n’est pas atteint.
