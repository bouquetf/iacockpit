# Comparaison avant correction

Le 23 décembre 2026, exports Inspect Code transmis pour 524a1db (20 h 06) et ada2f08 (20 h 07). Les deux racines ne divergeaient de leurs commits que dans .idea lors du contrôle. Les deux profils sur disque avaient le même SHA-256 et les deux catalogues Project Default les mêmes 2 706 entrées par règle, langage, plugin, version, gravité par défaut et activation. PythonCore 263.9005.84. SDK temurin-25 configuré. Les empreintes des quatre sources avant correction correspondent au reçu 004 du cycle 002. Les exports seuls ne garantissent pas la couverture des fichiers sans diagnostic.

## Résultats

Les 47 erreurs du projet existaient déjà. Dans les fichiers Python, 11 avertissements et 8 avertissements faibles antérieurs sont retrouvés, deux avertissements faibles apparaissent. Sur les quatre sources de la story, le comparateur a renvoyé 1 sur les rapports Python normalisés (référence 524a1db, candidat ada2f08 avec état local). Deux nouveaux, zéro aggravé, inchangé, amélioré ou résolu dans ce périmètre. Aucun message brut exporté dans le dépôt.

- PyPep8NamingInspection sur la déclaration de setUp, ligne 27 de tools/test_diagnostics.py.
- PyShadowingNamesInspection sur le nom guide, ligne 96 du même fichier.

Hors de cette comparaison ciblée, huit occurrences supplémentaires de HttpClientUnresolvedVariable se situent dans le fichier HTTP inchangé de la tâche 051 de #001. Les classes linguistiques TYPO, GRAMMAR_ERROR et STYLE_SUGGESTION sont distinguées des sévérités de code. Sur les quatre sources, trois occurrences TYPO supplémentaires correspondent aux libellés de workflow existants bilan et RENDRE dans les tests. La grammaire de l’audit historique et les autres documents restent hors du changement de code. Cet inventaire est antérieur à la correction et ne vaut pas preuve de clôture.
