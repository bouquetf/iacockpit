# 004 — collecte anticipée demandée, sans clôture

Le 25 décembre, 13h51–13h58, exécution locale depuis le worktree 027 par le coordinateur après avis d4. Les rapports originaux et leurs JSON normalisés sont privés, répertoire temporaire `%TEMP%\iac027-1798202982859`. Préserver le dossier pendant la revue. Les deux inventaires ont été contrôlés par `python -B tools/diagnostics.py --target 97325e7bd8df14c89da8e64073d6458e58071605 --snapshot` avant et après collecte. Même valeur aux deux lectures. Recopie octet par octet par git cat-file pour la référence et lecture du disque pour le candidat, contrôle de chaque blob avant analyse et après inspection. Aucune conversion implicite des CRLF des sources locales. Les seuls profils sont comparés après normalisation LF. SDK temurin-25 et caches isolés.

| Inventaire | Fichiers | Empreinte SHA-256 |
|---|---:|---|
| Référence 97325e7 | 1630 | 07f634a7e0febd33c256e530b55715f00c21d3169fbc582b4814da41c9966347 |
| Candidat local, même HEAD | 1713 | 9449157c695775bae7fcd7e9c98f713fd5b4977d03d71c4aa553782b208c447d |

L’empreinte candidate inclut les pièces de suivi à cet instant. Les reçus, plans et audits ultérieurs la font évoluer. Ne pas réattribuer ces résultats à un snapshot ultérieur.

## Contrôles sur chaque copie

Runner immuable `sha256:d8a2fb2886d44af48daeef20f29233fdc7f37db98d4bc71b7d41f91bc44a01a4`, utilisateur node, sans réseau ni montage du poste, 4 CPU, 8 Gio, tmpfs 10 Gio. Copie par flux tar. Gradle du poste 9.1.0 écarté. Bootstrap de confiance 9.9.4 en mode offline, JDK 25.0.5.1. Tâches installWeb, compileJava, compileTestJava, checkstyleMain, checkstyleTest, verifyModules, :verifyRunnerStage. Init script supplémentaire journalisant les entrées JavaCompile et le JAR Checkstyle. Journaux, XML, listes de sources et rapports JSON récupérés avant retrait des deux conteneurs. Durées totales 36,92 et 38,00 s.

| Outil | Sources attendues et présentes de chaque côté | Code de comparaison |
|---|---:|---:|
| javac 25 | 68/68 main et test | 0 |
| Checkstyle 10.26.1 | 68/68 via XML | 0 |
| TypeScript 5.9.3 | 39/39 avec tsc --noEmit --pretty false --listFiles | 0 |
| ESLint 10.17.0 | 27/27 avec eslint . --report-unused-disable-directives --max-warnings 0 --format json | 0 |
| IntelliJ IU-263.9005.84 Project Default | 444/460 puis 464/480 explicitement tracés | 2 |

Les quatre premières paires ne contiennent aucun diagnostic, donc zéro dans les cinq classes. Contrôles complémentaires réussis pour tsconfig.node.json et, côté candidat uniquement, copie identique de ci/runner/release.test.ts projetée dans web/tests après les exports ordinaires. TypeScript et ESLint 0, présence dans les listes vérifiée. Le projet web ne type pas tous les fichiers de configuration.

Comparaison par outil avec `python -B tools/diagnostics.py --target 97325e7 <ref> <can>` (SHA complet utilisé). Puis `python -B tools/validation_summary.py --target 97325e7 --full` avec une option --reports par paire. Résultat à quatre paires 0, cinq paires 2 avec un pending. Le code à quatre ne vaut pas validation globale.

## Inspection du projet entier

npm ci hors ligne sans scripts sur les copies IntelliJ, puis inspect.bat sur la racine sans restriction -d, profil .idea/inspectionProfiles/Project_Default.xml et caches privés, deux sorties 0. Le journal de traitement des usages ou des scripts n’atteste pas seul toutes les inspections. Seize chemins n’ont pas de ligne explicite d’analyse du code de chaque côté. Huit XML sous .idea, six scripts Kotlin, web/package-lock.json et web/tests/OutageAuthorizationService.java. Les documents hors inventaire n’entrent pas dans le classement.

Sur les fichiers requis, 17 puis 19 GRAMMAR_ERROR et une STYLE_SUGGESTION de chaque côté sans équivalence de gravité validée. Ne pas les déclasser arbitrairement. Tri exploratoire des autres signaux par chemin, règle, empreinte de l’élément et du contexte textuel. 288 stables, 12 disparus, 127 nouveaux dont 93 faibles, 23 avertissements et 11 erreurs SQL de résolution, aucune aggravation ou amélioration appariée. Le contexte textuel et l’indexation peuvent varier. Ce tri ne constitue pas un résultat exhaustif regressions-v1. Examiner les SQL, le modèle IDE et les gravités avant de décider de corrections. Aucun masquage ni modification produit.

**État** — collecte anticipée, D01 en attente. Le mandat de vérification ne prévoit pas de corrections. La clôture dépend de 003 et de la collecte sur le candidat stabilisé.
