# Revue de conception et diagnostics

## Vague 2 — qa_architecture

Examiner le diff complet de la story, ses appels et ses tests. Inclure les nouveaux fichiers et les modifications locales. Pour chaque axe, donner une observation vérifiable ou justifier son inapplicabilité.

- SOLID — vérifier les raisons de changer, la possibilité d’étendre un comportement, la substituabilité des implémentations et leurs contrats, la taille des interfaces côté consommateurs et le sens des dépendances métier/infrastructure.
- DRY — rechercher une même règle métier réimplémentée, notamment entre API, UI et tests. Distinguer une validation ergonomique d’une règle serveur faisant autorité. Ne pas fusionner des ressemblances accidentelles.
- KISS et YAGNI — examiner branches complexes, état mutable, couplage, abstractions spéculatives et facilité de tester les cas d’erreur.

Pour chaque écart, citer emplacement, scénario concret, conséquence et correction minimale vérifiable. Classer selon l’impact. Une préférence de style seule ne bloque pas. Un défaut de contrat ou un risque bloquant démontré impose NO GO.

## Vague 4 — qa_statique

Vérifier sur le dernier état du worktree. Pour une validation complète de code, couvrir backend et frontend. Pour une cible limitée, inclure les consommateurs affectés et justifier chaque exclusion. Documentation seule sans effet exécutable possible en non applicable.

1. Java 25 — depuis la racine, vérifier compileJava, compileTestJava, checkstyleMain et checkstyleTest dans le build. À défaut lancer `./gradlew compileJava compileTestJava checkstyleMain checkstyleTest --continue --warning-mode all` (Windows `.\gradlew.bat`). Vérifier les rapports XML main et test dans `build/reports/checkstyle/`. Examiner aussi les avertissements de configuration et les dépréciations imputables au dépôt.
2. Web — depuis web, lancer `npm run check` et `npm run lint` (Windows npm.cmd). Distinguer erreurs et avertissements selon la politique du plan. Examiner aussi les messages du build.
3. JetBrains — inspecter au minimum chaque fichier source, test et script modifié ou ajouté, avec le profil versionné `.idea/inspectionProfiles/Project_Default.xml`. Confirmer la racine, le SDK, les plugins requis, la fin de l’indexation et la correspondance avec les fichiers sur disque. Utiliser une inspection complète via le connecteur IDE si disponible (inclure les avertissements), ou un export Inspect Code du même état. À défaut, sur un poste ou runner sans autre instance ouverte, exécuter `idea64.exe inspect <racine> <profil-absolu> <nouveau-dossier-absolu> -v2`. Ne pas fermer une instance utilisateur. Vérifier la fin de l’analyse et les fichiers couverts, puis lire les problèmes XML et leurs sévérités. Un code de sortie nul, un export vide sans preuve de couverture ou une analyse limitée aux erreurs ne suffisent pas. Une sévérité inconnue nécessite un examen.

## Vague 6 — qa_synthese

Dans l’index inclure la revue de conception et un tableau par outil avec version/profil, révision et état local, périmètre, commande ou méthode, code de sortie, nombres d’erreurs et avertissements, preuve et statut. Compter aussi les avertissements faibles de l’IDE. Utiliser « inconnu » en l’absence de mesure. Documenter séparément les notifications purement externes (JVM, infrastructure) avec justification. Aucun contournement par suppression, exclusion opportuniste ou modification manuelle de code généré.

Avant la collecte, lire `diagnosticsPolicy` dans le plan du cycle concerné. Sur un plan historique sans champ ou avec `strict`, appliquer la règle historique ci-dessous. Suspendre sur version inconnue.

Pour les nouveaux cycles `errors-v1` et les audits autonomes sans plan, appliquer les [décisions Q1 à Q9](../../../../docs/specification/exigences-non-fonctionnelles.md). Consigner la revue SOLID, DRY, KISS et YAGNI. Comparer les contrôles requis avec `--policy errors-v1`. Une erreur nouvelle ou aggravée, une commande obligatoire en échec ou une preuve obligatoire manquante bloque. Les avertissements, même nouveaux ou aggravés, sont informatifs. Analyser séparément tout défaut avéré. JetBrains et son équivalent sont recommandés. Exclure les contrôles facultatifs de la synthèse obligatoire. Les instructions historiques de collecte IDE s’appliquent si cette mesure est retenue.

Avec `regressions-v1`, appliquer le [protocole de comparaison](../../../../docs/guides/workflow.md#comparer-les-diagnostics-statiques) par outil. Conserver la couverture exigée, inclure les effets indirects et vérifier les deux révisions, empreintes, profils, versions et périmètres. Compter séparément `new`, `worsened`, `unchanged`, `improved` et `resolved`. Seuls les deux premiers groupes de diagnostics imposent correction et **NO GO**, même au niveau faible. Une comparaison `pending` impose une nouvelle collecte ou une revue ciblée. Si elle reste impossible, rendre **NO GO** et consigner `- Blocage externe : oui` même avec tâches ouvertes. Ne jamais déduire le succès d’un build, des tests, de la sécurité, de l’architecture ou de la couverture de ce classement.

**Règle historique stricte.** Toute erreur ou tout avertissement dans le périmètre contrôlé, même antérieur, impose **NO GO**. Distinguer les causes antérieures et les transmettre sans modifier de travail étranger. Une inspection requise indisponible, périmée ou partielle impose **NO GO**, avec fiche de contrôle bloqué et condition de reprise. Regrouper les diagnostics de même cause. Utiliser le routage du dossier, puis vérifier la disparition du diagnostic avec le même outil.
