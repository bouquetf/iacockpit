# Développer une story IA Cockpit

## Vérifier un nouveau clone

Depuis la racine, utiliser Git et Python 3.11 ou plus récent. Les scripts de planification utilisent uniquement la bibliothèque standard. Selon le système, remplacer python par python3 ou py -3. Sur Windows, Scoop peut fournir les prérequis absents. Aucune installation globale n’est nécessaire pour lire les profils.

```sh
python -B tools/workflow.py --story 001
python -B .agents/skills/story-plan-fr/scripts/plan.py
python -B -m unittest discover -s tools
python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts
python -B -m unittest discover -s .agents/skills/story-docs/scripts
```

La première commande vérifie les skills, profils, liens, règles et graphe, puis le plan de tâches de 001. Sans --story elle accepte les stories encore sans tâches. Une copie neuve ne contient pas les preuves locales de chaque cycle. Ne pas déduire un verdict du nombre de tâches terminées. Les anciens guides de ia/skills sont des archives. La source active est [.agents/skills](../../.agents/skills/README.md).

Pour l’exécution complète prévoir JDK 25, le wrapper Gradle fourni, Node 22 avec npm et le fichier de verrouillage web, Docker avec Compose v2 et PowerShell 7 sur les systèmes sans Windows PowerShell. Configurer JAVA_HOME et lancer `npm --prefix web ci` dans chaque worktree neuf. Utiliser `sh gradlew build` sur POSIX ou `.\gradlew.bat build` sur Windows. Sur Windows préférer npm.cmd. Le script UI est `pwsh -NoProfile -File web/scripts/validate-ui.ps1`. Les suites Playwright tournent dans Docker. La CLI Playwright interactive est facultative. Pour les inspections JetBrains requises, fournir un IDE configuré avec le profil du dépôt ou le rapport complet du même contenu inspecté sur un poste compatible. Un outil requis absent reste un blocage visible.

Vérifiez `java -version` et `./gradlew --version` (sous Windows, `.\gradlew.bat --version`). Utilisez un JDK 25 pour `JAVA_HOME`, le SDK du projet IntelliJ et la JVM Gradle. Choisissez le niveau de langage 25 et synchronisez le projet. Gradle sélectionne la chaîne de compilation Java 25 pour la compilation et les tests. Les images de construction et d’exécution utilisent également Java 25.

## Consulter le schéma PostgreSQL depuis IntelliJ

En attendant la base de test, la source locale d’IntelliJ vise temporairement la base **de production** du [déploiement Compose par défaut](../../compose.yaml). Les tests Quarkus et Chromium continuent à utiliser des bases jetables. Ne jamais les diriger vers cette source.

Sur la machine du déploiement, vérifier que le service `db` est déjà actif. Démarrer uniquement le [relais facultatif](../../compose.ide.yaml) depuis la racine.

```sh
docker compose ps db
docker compose -f compose.yaml -f compose.ide.yaml up -d --no-deps ide-postgres
```

Le relais publie `127.0.0.1:15432` vers `db:5432`. Les autres processus de cette machine peuvent aussi atteindre le port. Le relais ne filtre pas les requêtes et PostgreSQL conserve la responsabilité de l’authentification.

Dans **Database → Data Sources and Drivers**, sélectionner **IA Cockpit - Production PostgreSQL (127.0.0.1:15432)** ou créer une source PostgreSQL locale pour la base `iacockpit`. Utiliser cette URL JDBC sans identifiants.

```text
jdbc:postgresql://127.0.0.1:15432/iacockpit?readOnly=true&readOnlyMode=always&options=-c%20default_transaction_read_only%3Don
```

Conserver le mot de passe dans le coffre de l’IDE. Les options JDBC demandent une session en lecture seule. Elles ne restreignent pas les droits du compte sur le serveur. Vérifier **Test Connection**, sélectionner le schéma `public` et synchroniser les métadonnées. Le fichier local `.idea/dataSources.xml` est ignoré par Git. Vérifier dans **Settings → Languages & Frameworks → SQL Dialects** le dialecte PostgreSQL du projet et le dialecte H2 des anciennes ressources de test H2, si elles existent localement.

Un écart entre les entités de la branche et le schéma déployé peut signaler une migration en attente. Comparer les migrations sur une base jetable avant toute décision de déploiement. Ne pas exécuter Flyway depuis une inspection IDE.

Pour fermer l’accès, arrêter uniquement le relais.

```sh
docker compose -f compose.yaml -f compose.ide.yaml stop ide-postgres
```

Lorsque la base de test sera disponible, remplacer l’hôte, le port, la base et le compte dans la source IntelliJ, la renommer et vérifier la cible avant de synchroniser les métadonnées. Arrêter le relais de production et retirer sa configuration devenue inutile.

## Politique des nouveaux cycles

Appliquer les [décisions transversales](../specification/exigences-non-fonctionnelles.md). Les nouveaux plans utilisent `errors-v1`. Ajouter `--policy errors-v1` aux commandes de comparaison `tools/diagnostics.py` et `tools/validation_summary.py`. Comparer les outils obligatoires, conserver les avertissements recensés sans bloquer sur leur seule présence. Une erreur nouvelle ou aggravée et une preuve obligatoire manquante restent bloquantes. La revue de conception Q6 reste obligatoire. Les inspections IDE ou équivalentes sont recommandées et se traitent séparément. Les règles plus strictes ci-dessous concernent les anciens plans. Ne pas modifier leurs verdicts.

## Vérifier les diagnostics avant de clôturer une correction

Les tâches de correction et la validation finale utilisent le même niveau d’exigence. Conserver les preuves dans un dossier neuf sous `build/validation/` et résumer les résultats dans le reçu de la tâche. Pour un nouvel audit, terminer la première ligne de l’index par le verdict exact attendu par `cycle.py bilan`.

1. L’agent `fix_outillage` relève la racine, le commit, le diff local, le JDK Gradle, le niveau de langage du projet et le SDK de l’IDE. Vérifier la fin de l’indexation et les plugins Java, Quarkus, Database Tools, JavaScript et Python. Dans **Inspect Code**, choisir le profil **Project Default** du dépôt et contrôler les fichiers modifiés et ajoutés, y compris les scripts, les tests et le client généré. Conserver l’export XML et la liste des chemins couverts. Ne pas lancer un second processus d’inspection sur une instance utilisateur en service.
2. Pour une mesure par le connecteur, appeler `get_file_problems` avec la racine explicite et `errorsOnly=false` pour chaque fichier. Comparer les chemins normalisés, les empreintes des fichiers avant et après lecture et les diagnostics par sévérité, ligne, colonne et message. Rejouer les chemins modifiés pendant la collecte. Une absence de réponse ou un profil non attesté bloque la validation. Compter aussi les avertissements faibles. Garder les alertes des fichiers locaux étrangers dans une rubrique distincte.
3. Vérifier le profil avec une copie temporaire dans un répertoire analysé. Le dictionnaire HTTP reconnaît `Idempotency-Key`. Une faute de frappe doit rester signalée. Le XML Checkstyle utilise la DTD 1.3 fournie avec Checkstyle 10.26.1 dans `com/puppycrawl/tools/checkstyle/configuration_1_3.dtd`. Comparer la copie du dépôt à celle de la distribution lors des mises à jour. Un élément inconnu doit déclencher une erreur. Ne jamais exclure les fichiers à corriger.
4. Si l’export manque, documenter le blocage de la validation. Lors de la planification, distinguer la collecte de preuves des défauts reproductibles indépendamment du profil, comme une promesse ignorée ou une dépendance obsolète. Confier ces corrections sur mandat explicite au spécialiste concerné. Garder les tâches dépendantes ouvertes jusqu’à la vérification de leurs prérequis. Une relecture indépendante par `qa_statique` et une nouvelle inspection sont nécessaires avant clôture.
5. Pour les dépendances, comparer `npm.cmd --prefix web ci` sur deux copies jetables et vérifier le verrou, les dépréciations et les versions Node locales et Docker. Avec npm 11.19, `npm.cmd --prefix web install-scripts ls` liste les scripts sans décision. Examiner chaque script avant de l’autoriser. Le projet refuse le message de financement facultatif du générateur et autorise l’installation du binaire esbuild pour la seule version examinée. Réexaminer ce choix lors de chaque mise à jour. Conserver les résultats du typage, du lint, des tests, du build et de la suite Chromium isolée.

## Comparer les diagnostics statiques

Chaque nouveau `cycle.py debut` inscrit `diagnosticsPolicy` dans le plan. Le bilan reprend cette valeur. Les anciens plans `regressions-v1` conservent leurs règles. Une reprise conserve le plan existant. Sans plan, sans champ ou en mode `strict`, toute erreur ou alerte reste bloquante. Une valeur inconnue ou mal formée bloque la reprise et le bilan, même avec un audit GO. Aucun résultat n’est écrit. Reprendre avec une version du script qui reconnaît la politique du plan. Pour revenir au mode strict sur les cycles futurs, fixer `DIAGNOSTICS_POLICY` à `"strict"` dans `cycle.py`. Ne modifier aucun ancien plan, index ou verdict.

Depuis la racine, désigner la cible locale vérifiée et conserver les rapports hors du dépôt. Exemple pour une cible `master` locale actualisée et deux rapports dans le dossier parent.

```sh
python -B tools/diagnostics.py --target master --snapshot
python -B tools/diagnostics.py --target master ../reference.json ../candidate.json
```

En local, vérifier que `reference.revision` est l’unique ancêtre commun de HEAD et de la cible. Pour une fusion, utiliser un candidat propre et ajouter `--combined` aux deux commandes avec le SHA cible au lieu de `master`. La cible doit être un ancêtre strict du candidat et la plage introduite ne doit contenir aucune fusion, même suivie de commits linéaires. Les empreintes SHA-256 couvrent les chemins et identifiants de blobs de la référence et les octets locaux du candidat, fichiers non suivis non ignorés compris. Les conversions de fins de ligne peuvent donc changer l’empreinte. Les liens symboliques et sous-modules ne sont pas pris en charge.

1. Relever le snapshot avant et après collecte. Analyser la référence dans une copie isolée fidèle au commit et le candidat sur disque. Recommencer si un contenu change. Vérifier séparément les dépendances, entrées ignorées, options et profils. Conserver les attestations de couverture et les rapports originaux en lieu sûr. La CLI vérifie les empreintes et les métadonnées déclarées, la revue atteste la fidélité des exports et de leur normalisation.
2. Pour chaque outil, produire deux fichiers JSON UTF-8 comme ci-dessous. Reporter `revision` et `fingerprint` du côté correspondant. Utiliser des chaînes non vides et identiques pour l’outil, sa version, l’empreinte de sa configuration et la définition du périmètre. Attester `complete` uniquement après analyse complète du même périmètre logique, y compris les fichiers affectés indirectement. Un tableau vide exige la même preuve.
3. Fournir une entrée par occurrence avec chemin Git relatif exact, règle, symbole qualifié, empreinte du contexte stable hors ligne et gravité `weak`, `warning` ou `error`. Ne pas exporter de message brut. Si une identité ou une gravité est incertaine, demander une revue.

```json
{
  "revision": "<commit>",
  "fingerprint": "<sha256>",
  "tool": "lint",
  "version": "1.0",
  "profile": "<configuration-digest>",
  "scope": "all-project-sources",
  "complete": true,
  "findings": [
    {"path":"tools/workflow.py","rule":"unused","symbol":"main","context":"<context-digest>","severity":"weak"}
  ]
}
```

Le rapprochement suit les renommages Git puis les déplacements uniques à contenu identique, y compris les textes passés de LF à CRLF. Si une suppression et un ajout encore sans correspondance portent la même règle, le même symbole et le même contexte, la comparaison renvoie `pending` (code 2), même si la gravité change. Pour un fichier déplacé, modifié et encore non suivi, attendre son indexation dans le flux normal. Vérifier que `git diff -M --name-status <référence> --` indique un renommage (`R`), puis relancer la comparaison avec des empreintes à jour. Si le doute persiste, demander une revue ciblée. À identité égale, consommer les gravités identiques en premier puis les autres par gravité décroissante, une seule fois par occurrence. Conserver dans l’index la politique, les métadonnées vérifiées, les empreintes, les codes et les totaux par classe. La sortie donne le SHA-256 UTF-8 de chaque métadonnée et masque le contexte via un identifiant SHA-256 du tableau JSON Python par défaut `[chemin après renommage, règle, symbole, contexte]`.

- Le code 0 (`pass`) permet de poursuivre. Consigner séparément les diagnostics inchangés (`unchanged`), améliorés (`improved`) et résolus (`resolved`).
- Le code 1 (`regression`) impose **NO GO** et correction des diagnostics nouveaux (`new`) ou aggravés (`worsened`), même faibles.
- Le code 2 (`pending`) ou une preuve ambiguë exige une collecte ou revue ciblée. Si la comparaison reste impossible, rendre **NO GO**, ouvrir une fiche de contrôle bloqué et inscrire hors tableau la ligne exacte `- Blocage externe : oui`. Le bilan produit `PAUSE` même avec tâches ouvertes. Après preuve valide, bilan transmis et reprise explicite, utiliser `cycle.py debut <id> --accord <cycle> --objectif "<objectif choisi>" --nouvelle` puis un nouvel audit.

Poursuivre les contrôles indépendants et exiger compilation, tests, sécurité, architecture et couverture. Le code de comparaison seul ne vaut jamais décision de livraison.

### Préparer et vérifier une équivalence d’inspection JetBrains

Utiliser cette voie uniquement si une revue indépendante peut établir la même couverture que **Project Default** sur les deux contenus. Les exports natifs complets restent utilisables directement. Depuis la racine de confiance avec Python 3.13 et JDK 25, choisir un dossier privé neuf hors dépôt, dont le parent existe. Dans les exemples PowerShell, `$target` désigne le SHA cible. Ajouter `--combined` à **tous** les appels pour un candidat combiné propre. Garder les instantanés avant et après collecte comme indiqué ci-dessus.

```powershell
python -B -m tools.inspection_equivalence prepare --target $target --directory ../inspection
```

Le code 0 de `prepare` signifie uniquement que le brouillon `decision.json` existe. Sans export, chaque chemin est manquant. Pour chaque côté (`reference`, `candidate`), consulter `sides` puis `expected` (inventaire CI), `missingDirect` (hors inspection directe) et `missing` (sans aucune pièce). Le champ `template` fournit le modèle JSON à copier pour chaque pièce. Déplacer le brouillon en lieu sûr hors de ce dossier avant de relancer la même commande avec les pièces. Aucun écrasement automatique.

Le résumé de `prepare` compte séparément, pour chaque côté, les chemins sans pièce (`missing`) et les chemins dont la pièce déclare `complete: false` (`incomplete`). Les deux compteurs doivent être nuls avant vérification.

1. Dans chacun des deux sous-dossiers créés, déposer `direct.json` pour la partie réellement inspectée et un `extra-<id>.json` par complément, avec un identifiant en lettres ASCII, chiffres, tirets ou soulignements. Utiliser les mêmes noms de pièces JSON des deux côtés et une valeur `command` identique pour chaque paire de même nom. Ne garder que ces fichiers et les preuves brutes qu’ils référencent. Renseigner `proof` avec un simple nom de fichier adjacent distinct des noms réservés, par exemple `run-1.zip`, et `proofSha256` avec le SHA-256 hexadécimal minuscule de ses octets. Conserver les originaux privés.
2. Garder les champs préremplis, notamment côté, révision, empreinte, profil et périmètre. Renseigner `version` avec la même version IDE de référence, `command` avec la commande effective et la version de chaque outil utilisé, `durationMs` avec une durée entière positive. Lister les chemins Git exacts dans `covered`, une seule fois par côté sur l’ensemble des pièces. Copier chaque occurrence dans `findings` au format précédent, y compris les doublons. Conserver les niveaux natifs `GRAMMAR_ERROR` pour `GrazieInspection` et `STYLE_SUGGESTION` pour `GrazieStyle`. Attester `complete: true` uniquement pour une pièce complète sur ses chemins. Une simple vérification de syntaxe ne démontre pas l’équivalence.
3. Relancer `prepare`. Faire confronter par le relecteur les deux inventaires, commandes, versions, règles attendues, tentatives et multiplicités aux preuves et aux occurrences exportées. Examiner les doublons signalés dans `duplicates`. Exiger `missing` vide des deux côtés. Dans le nouveau `decision.json`, justifier chaque pièce dans `reasons` sous son côté et son nom de fichier, en expliquant la couverture des chemins et tout doublon. Pour chaque entrée de `levels`, renseigner `severity` (`weak`, `warning` ou `error`) et motiver le classement dans `reason` pour les deux versions. Toute ambiguïté suspend l’approbation.
4. Obtenir par un canal indépendant, hors candidat, le SHA-256 approuvé des octets du dossier de décision final `decision.json`, qui inclut les empreintes des pièces et des preuves. Utiliser cette valeur dans `$approved`. Choisir un répertoire de sortie neuf hors du dépôt et du dossier de décision.

```powershell
python -B -m tools.inspection_equivalence verify --target $target --directory ../inspection --approved $approved --output ../verified
python -B tools/diagnostics.py --target $target ../verified/reference.json ../verified/candidate.json
```

Exécuter la seconde commande seulement après un code 0 ou 1 de `verify`. Les deux rapports conservent les occurrences et cumulent les durées des pièces. Archiver `receipt.json` qui relie leurs empreintes au dossier approuvé. Le code 1 signale une régression, même faible. Le code 2 laisse la comparaison en attente sans produire de rapports. Pour vérifier ce refus, omettre `--approved`. Les tests synthétiques `python -B -m unittest tools.test_inspection_equivalence` couvrent ces trois issues.

La CI reconnaît uniquement les déplacements uniques à contenu identique. Git peut aussi reconnaître un renommage avec modification. Si la CI refuse le rapprochement ou si les deux méthodes classent différemment une occurrence, même à totaux égaux, `verify` retourne 2 sans produire de rapports.

L’outil vérifie les empreintes et les déclarations. La personne indépendante atteste la fidélité des exports aux originaux, la couverture effective et le bien-fondé des correspondances. Un condensat fourni par le candidat ou le succès d’un test synthétique ne constitue aucune approbation. Pour la [revue CI](../../ci/README.md#revue-indépendante), ne reprendre les objets `jetbrains` que si les révisions et empreintes correspondent exactement aux inventaires de la tentative. La revue complète du paquet et son approbation restent obligatoires.

## Synthèse locale des comparaisons

Sous `regressions-v1`, produire les rapports précédents hors de l’arbre analysé. Depuis la racine, fournir toutes les paires obligatoires dans un ordre stable, avec les mêmes emplacements pendant l’attente.

```sh
python -B tools/validation_summary.py --target master --reports ../reference.json ../candidate.json
```

Répéter `--reports` par outil. Le JSON v1 donne `verdict` (mêmes codes 0, 1 et 2 que ci-dessus), `full`, `promotion` toujours faux, `action` et, en attente, éventuellement `waiting`. Dans `counts`, `required` compte les paires déclarées, `calls` les appels de classification, `reused` les classifications évitées, `pending` les paires en attente, `duration_ns` le temps monotone total et `tokens: null` une mesure indisponible. `regressions` indique l’indice de la paire à partir de zéro, l’identifiant #056 et la gravité. Consulter `reports` pour retrouver les détails expurgés des comparaisons effectuées. Garder les originaux privés.

- `continue` poursuit l’audit selon le verdict. `review` exige une revue. Une régression ou une couverture incomplète bloque la livraison.
- Si la publication locale d’un rapport obligatoire échoue, `review` conserve les régressions connues, sans fournir de lien pour le rapport manquant ni de nouveau jeton. Après réparation, signaler explicitement le rétablissement en relançant la même commande sur les mêmes paires, sans `--waiting` pour cette panne. Écarter aussi tout ancien jeton bloqué par cette panne locale. Aucune relance automatique. Si une véritable attente externe précédait la panne, conserver son jeton pour `--waiting` sur le même candidat. La panne ne consomme pas la reprise.
- `wait` suspend les missions et les cycles. Attendre une notification externe, sans interrogation périodique. Sur le même candidat, ajouter `--waiting <jeton>` à la commande si le jeton existe. Si les fichiers sont inchangés et le bilan local intact, le jeton restitue les rapports expurgés, les régressions et le nombre exact de paires en attente, sans Git ni comparaison. Les compteurs de la notification `calls` et `reused` restent à zéro. Le verdict reste `regression` si une régression est connue, sinon `pending`. Un jeton ne peut jamais établir un succès. Omettre le jeton après toute modification du candidat, de la cible ou du plan.
- Si un rapport déjà publié disparaît, devient illisible ou change pendant l’attente, `review` conserve les liens vérifiés, les régressions et le nombre de paires externes attendues. Rétablir les droits de lecture ou restaurer les octets d’origine depuis une copie fiable. Vérifier que l’empreinte SHA-256 de chaque rapport correspond à son nom sans extension. Relancer explicitement la commande avec le même `--waiting <jeton>` pour confirmer le retour à `wait`. À réception de la preuve externe, la déposer à l’emplacement prévu puis notifier sa réception avec cette même commande.
- `resume` permet une seule reprise explicite. `already-processed` interdit de redéléguer. Le dossier privé `build/validation/comparisons` conserve la décision SQLite par révision, empreinte, paires et preuve. Si une interruption survient après enregistrement et avant réception de la réponse, rapprocher manuellement le bilan des missions avant de reprendre.

La vérification porte sur les entrées, la base Git, les renommages, les dépendances du comparateur, la commande, les versions, l’environnement, le profil et le périmètre. Seul un succès complet et intact est réutilisable. À empreinte Git inchangée, corriger le rapport d’un outil préserve les autres comparaisons. Une nouvelle empreinte globale impose de renouveler toutes les preuves #056 liées à l’ancienne. La synthèse ne lance pas les analyseurs. Ajouter `--full` pour recalculer toutes les paires sans consulter le cache. Vérifier la liste contre le plan. Le build de confiance seul vérifie une fois toute la couverture finale sur le candidat isolé et son résultat prime, même en cas d’échec.

### Mesure reproductible

Avant activation, conserver les neuf lignes de `python -B tools/validation_metrics.py` en UTF-8 dans `build/057/baseline-final.jsonl`. Pour vérifier l’archive, passer ce script à `python -B -` depuis la racine. En l’absence d’archive, il rejoue les séries avec un cache neuf par paire et conserve les 54 lignes. Utiliser un autre nom de fichier pour une nouvelle campagne.

```python
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, 'tools')
import validation_metrics as metrics
from validation_evidence import EvidenceStore

root = Path('build/057')
baseline = [json.loads(line) for line in (root / 'baseline-final.jsonl').read_text(encoding='utf-8-sig').splitlines()]
archive = root / 'paired/measures.json'
order = [(0, False), (0, True), (1, True), (1, False), (2, False), (2, True)]
if not archive.exists():
    rows = []
    for series, cached in order:
        def record(row):
            rows.append(dict(row, series=series, cached=cached))
        if cached:
            with tempfile.TemporaryDirectory() as folder:
                metrics.benchmark(record, lambda pair: EvidenceStore(Path(folder) / str(pair), reference='fixture').check)
        else:
            metrics.benchmark(record)
    archive.parent.mkdir(parents=True, exist_ok=True)
    with archive.open('x', encoding='utf-8') as output:
        json.dump(rows, output, indent=2)
rows = json.loads(archive.read_bytes())
assert len(baseline) == 9 and len(rows) == 54
for i, row in enumerate(rows):
    assert (row['series'], row['cached']) == order[i // 9]
    old = baseline[i % 9]
    assert all(row[k] == old[k] for k in old if k not in ('duration_ns', 'calls', 'rerun', 'reused'))
for phase in metrics.PHASES:
    totals = []
    for cached in (False, True):
        group = [r for r in rows if r['phase'] == phase and r['cached'] == cached]
        assert len(group) == 9
        totals.append([sum(r[k] for r in group) for k in ('duration_ns', 'calls', 'rerun', 'reused')])
    print(phase, totals, totals[1][0] - totals[0][0])
```

Sous Windows AMD64 avec Python 3.13.7, les séries 0 et 2 commencent par le contrôle complet, la série 1 par le cache. Chaque passage enchaîne trois paires de scénarios à froid puis à chaud. Les 27 comparaisons concordent avec la référence initiale. Les temps cumulés en millisecondes incluent la gestion du cache. Les appels comptent les compilations Python, à raison d’une par contrôle rejoué. Les tokens sont indisponibles. Ces durées exploratoires montrent un surcoût à froid et ne mesurent pas la CI.

| Phase | Complet | Cache | Écart | Appels complet → cache | Réemplois |
| --- | ---: | ---: | ---: | ---: | ---: |
| Défaut | 716,0898 | 1 224,0756 | +507,9858 | 18 → 18 | 0 |
| Correction | 655,9635 | 423,4707 | −232,4928 | 18 → 9 | 9 |
| Rejeu | 626,4681 | 32,7617 | −593,7064 | 18 → 0 | 18 |

## Suivre les exigences non fonctionnelles

1. Dans la spécification générale ou thématique, décrire chaque exigence retenue sous un titre unique tel que `### NFR-A11Y-001`. Préciser la source, les parcours concernés, les conditions, le résultat observable et la preuve attendue. Garder les propositions hors de ces titres.
2. Dans les critères d’acceptation de la story puis dans le contexte de chaque tâche, écrire une seule ligne telle que `- NFR: NFR-A11Y-001 NFR-PERF-002` avec les seuls identifiants concernés. Utiliser `- NFR: NONE` en l’absence de critère applicable et expliquer pourquoi à la ligne suivante.
3. Après découpage, lancer `python -B tools/workflow.py --story 001` avec le numéro réel. Le contrôle rapproche les identifiants des titres de spécification, de la story et des tâches ouvertes ou terminées. Une ancienne story sans déclaration reste à examiner manuellement.
4. À la clôture, rapprocher chaque exigence de ses assertions, des résultats et du rapport sur la révision testée. Vérifier aussi les omissions dans la story et les exclusions. La présence d’un identifiant ne démontre pas la conformité.

Par exemple, si la spécification exige que le focus revienne sur la commande de sauvegarde après un refus, la story décrit ce comportement et la tâche teste le refus au clavier. Une trace montrant le focus peut couvrir ce critère. Si la spécification exige aussi une annonce audible, prévoir une vérification qui permette de l’entendre.

## Interruption pour risque cyber

Avant une vérification de sécurité, le parent précise dans le mandat le comportement attendu, la cible autorisée, les limites d’intervention et la preuve nécessaire. Privilégier les tests de régression locaux sur données fictives. Si une preuve établit déjà le défaut sur la même version et dans les mêmes conditions, la transmettre au relecteur sans rejouer le scénario. Elle ne valide pas le correctif. Un test simulé ne remplace pas une intégration obligatoire.

Le tour peut s’interrompre sans message final. **Avant de déléguer ou de lancer le contrôle**, noter dans le `suivi.md` du cycle la tâche, le HEAD, l’empreinte du diff, la mission, les ressources réservées et les rapports attendus. Dès réception d’un résultat, consigner son état et le chemin de la preuve avant de poursuivre. Hors cycle, utiliser le dossier local de validation ou le reçu de tâche. En lecture seule, se limiter à la restitution. Exclure secrets, journaux bruts et données personnelles.

Si Codex signale `cyber_policy` ou un refus équivalent, suspendre l’action et ses dépendances. Ne pas la réessayer automatiquement ni la confier à un autre agent. Si le tour s’est déjà arrêté, appliquer cette règle à la reprise. Distinguer une interruption inexpliquée d’un refus confirmé. Vérifier les missions, processus, réservations, modifications et rapports avant toute nouvelle exécution. Ne jamais déduire un succès ou un arrêt de l’absence de réponse.

Consigner le blocage, les preuves acquises, les contrôles manquants et la prochaine action permise. Poursuivre les travaux indépendants autorisés, par exemple une correction fondée sur une preuve vérifiée. Pour un contrôle manuel, suivre les règles ci-dessous. Ne reprendre l’action suspendue qu’après résolution du blocage et selon les [règles de reprise](../../.agents/skills/story-loop-fr/references/reprise.md). Garder la tâche ouverte si un critère manque. En audit, un contrôle obligatoire indisponible impose **NO GO** et une fiche avec la ligne hors tableau `- Blocage externe : oui`.

### Contrôles de sécurité manuels

Dès la planification, réserver les tests d’intrusion à l’opérateur autorisé. Identifier les autres contrôles de sécurité confiés à cet opérateur et les critères qui acceptent une preuve manuelle. Laisser ces contrôles en attente sans les lancer ni les déléguer. Les tests de régression ordinaires restent automatisés.

Pour chaque contrôle manuel, transmettre le critère, la cible autorisée, la révision exacte et le résultat attendu. Au retour, le relecteur vérifie la date, l’environnement, le SHA et l’empreinte des changements locaux éventuels, le résultat observé et la référence du rapport expurgé. Reporter la décision dans le suivi. Une preuve absente, périmée ou en échec bloque le critère obligatoire. Une preuve manuelle ne remplace ni Jenkins ni une autre automatisation imposée.

## Piloter le workflow

- Pour cadrer une évolution utiliser $specification-fr puis $story-fr. Le [plan](../stories/plan-implementation.md) tient compte des priorités fonctionnelles en plus du graphe.
- Pour préparer un lot sans écrire de branche utiliser $story-orchestrator-fr plan stories 025 030. Préciser ensuite la base intégrée pour une exécution réelle. $story-prepare-fr réserve un worktree, vérifie les capacités, puis prépare conception, risques et tâches.
- $story-loop-fr story 002 traite une story déjà découpée. $story-task-fr isole une tâche. $validation-workflow-fr story 002 base master exécute un audit indépendant si master est la base choisie. Sans base explicite vérifier le périmètre, en particulier les commits déjà réalisés.
- Contrôler conception, stratégie non fonctionnelle et seuils avant le code. Lancer les vérifications courtes avant clôture, puis les suites globales, contrôles IDE, parcours et mesures avant verdict. Faire le bilan après chaque cycle. Présenter la valeur, la conception, les vérifications, les corrections restantes et les limites selon [le modèle de bilan](../../.agents/skills/story-bilan-fr/SKILL.md). Attendre le choix humain entre pause, objectif du prochain cycle et livraison sur GO confirmé. Même CONTINUER exige cet accord. Pour ouvrir le cycle 004 de la story 031 après accord, utiliser par exemple `cycle.py debut 031 --accord 003 --objectif "Vérifier les inspections"`. Une reprise du cycle ouvert conserve son plan. Après deux cycles au maximum ou blocage, seule une demande de reprise motivée ouvre une nouvelle série. Sur GO, mettre à jour le guide et le changelog fonctionnels, puis rendre la main.
- La publication exige un accord. Après chaque fusion dans master, y compris les correctifs et la clôture, suivre [le nettoyage de story](../../.agents/skills/story-cleanup-fr/SKILL.md). Vérifier sur GitHub les intégrations concernées et l’absence de commit de fusion dans master avant et après le retrait des espaces et branches dédiés. Signaler les éléments conservés et les motifs. Aucun déploiement produit automatique. La [CI/CD locale](../specification/ci-cd-locale.md) suit un cycle distinct. Le [cluster Jenkins](../architecture/adr-002-jenkins-local.md) possède son propre Compose. Les commandes du cockpit ne doivent jamais gérer cette pile.

Sans intégration native, ouvrir le SKILL.md de chaque étape et transmettre au client le contenu du profil correspondant dans .codex/agents. Déclarer les limitations de contexte. Respecter la [gouvernance](../architecture/gouvernance-agents.md). Les contrôles Python vérifient les déclarations, sans exécuter les modèles ni créer les permissions système.

## Clôture après fusion

Une story conserve son numéro pendant la validation et la revue. Après confirmation de sa livraison dans `master`, suivre [la clôture](../../.agents/skills/story-delivery-fr/SKILL.md) dans un worktree propre sur la dernière révision intégrée. Par exemple, `python -B tools/complete_stories.py 001` déplace `docs/stories/001/` vers [001-done](../stories/001-done/story.md). Les tâches facultatives restent visibles. Le planificateur considère les prérequis livrés comme satisfaits. Ce changement est indépendant de la suppression du worktree.

## Historique linéaire

Dans chaque nouveau clone de confiance, lancer `python -B tools/linear_history.py`. La configuration Git locale impose les avances rapides pour les fusions et les mises à jour. Le hook versionné refuse aussi les commits de fusion inclus dans les nouvelles révisions de master, story/* et integration/*. L’installation copie le hook depuis .githooks dans le répertoire Git commun à tous les worktrees. Elle refuse de remplacer un hook différent. Après une évolution du hook, comparer les versions et intégrer les modifications locales avant de réinstaller. Le tag workflow/linear-v3 identifie cette version.

Actualiser la cible. Rejouer les commits divergents sur cette base dans une branche de préparation, résoudre les écarts et revalider. Depuis master, vérifier que `git merge-base --is-ancestor HEAD <candidat>` réussit et que `git rev-list --merges HEAD..<candidat>` est vide avant `git merge --ff-only <candidat>`. Vérifier ensuite le SHA et le graphe. Pour les PR, y compris de clôture, utiliser uniquement Rebase and merge ou Squash and merge. Activer la protection d’historique linéaire côté hébergeur pour les autres clients. Aucun push forcé.

La référence historique du runner #026 est conservée séparément sous le tag `ci/026-runner-source`. Pour transférer le dépôt, inclure ce tag et vérifier la présence de l’objet Git approuvé avant de préparer le runner.

## Nettoyage après chaque fusion

Après un rebase ou un squash, les anciens SHA peuvent rester divergents. Comparer chaque source enregistrée, branche de préparation et tête de PR à la plage réellement intégrée avec [le vérificateur en lecture seule](../../tools/verify_integration.py). Le [workflow de nettoyage](../../.agents/skills/story-cleanup-fr/SKILL.md) détaille les contrôles de contenu et les suppressions conditionnées au SHA. Inclure les branches locales, distantes, de suivi et les worktrees dédiés. Conserver les espaces modifiés, les branches actives et les preuves uniques. Signaler chaque retrait différé et son motif.

## Validation Jenkins avant fusion

Créer une PR distincte par story. Indiquer clairement son numéro cible dans le titre, par exemple `[#031] Sécuriser les mutations de la passerelle`. Vérifier cette correspondance avant la fusion.

Pour chaque livraison par PR, y compris les clôtures, conserver une séparation entre l’autorisation de publier la branche et celle de fusionner la PR.

1. Après le GO et l’autorisation de publication, créer les commits, pousser la branche et comparer le SHA complet de HEAD à celui de la branche distante avec `git ls-remote origin refs/heads/<branche>`. Relever le SHA cible de master. Préparer la PR sans fusion automatique.
2. Depuis le clone de confiance, suivre le [guide CI](../../ci/README.md#observation-locale-et-reprise). Autoriser le nom publié dans `monitor.json`. L’observateur synchronise l’origine et les pointes dans le clone isolé. Le job `iacockpit-branches` traite la référence réelle avec sa cible master. Le job `iacockpit-master` accepte exclusivement `refs/heads/master` sans cible. Les deux utilisent la définition de confiance, même si le candidat contient un Jenkinsfile. `METADATA ONLY` ou `BUILD ONLY` bloque la livraison.
3. Suivre la demande en file, son exécution et son statut terminal. Pour une installation locale, consulter `python -B -m ci --config "<configuration>" status` puis `python -B -m ci.evidence --config "<configuration>" --width 120 <tentative>` dans l’installation de confiance. Attendre SUCCESS et un manifeste vérifié PASS. Vérifier le SHA demandé contre le SHA publié. Si le test porte sur un commit synthétique, examiner son arbre et ses parents cible puis source. Une intégration linéaire exige ensuite un nouveau contrôle de la révision effectivement proposée. Obtenir aussi le verdict [Promotion PASS](../../ci/README.md#qualifier-le-paquet-et-décider-localement) sur le même build. En cas d’échec, d’annulation, d’expiration ou de preuve manquante, bloquer la fusion, expliquer le problème et conserver les preuves.
4. Conserver les noms et SHA des branches sources avant tout rejeu, la branche publiée et la cible avant fusion. Présenter à l’utilisateur la PR, la cible et sa révision, le SHA publié, le job, le numéro du build, la tentative, le résultat, les réserves et le lien ou le rapport conservé. Demander explicitement l’autorisation de fusionner cette révision et l’accord distinct de retirer les branches distantes dédiées nommées après intégration, puis arrêter. Un GO local ou un accord antérieur à la validation Jenkins ne vaut pas accord de fusion.
5. Seulement après accord, revérifier la tête de PR, la cible, la linéarité et les contrôles du candidat combiné. En cas de changement, suspendre, réactualiser, revalider le candidat et redemander l’accord. Utiliser la protection par SHA de la tête de PR lors de la fusion linéaire, puis vérifier le résultat sur master. Aucun déploiement implicite.

6. Après rebase ou squash, vérifier le SHA intégré publié sur master, puis retrouver **une tentative distincte** de `iacockpit-master`. Exiger `sha = requestedSha = testedSha` au SHA intégré, les parents Git réels, la cible vide, les rapports et l’empreinte du paquet propre à ce build. Un arbre identique au candidat combiné ne transfère aucun verdict. Refaire la revue sur ce paquet avant de le proposer pour un déploiement personnel.

### Déclencher et retrouver les deux builds

Dans un terminal de confiance avec le même `CI_HOME` et le courtier avec navigateur déjà démarré, préférer `watch` pour la surveillance continue. Pour un passage ponctuel en son absence, utiliser les commandes suivantes avant fusion, puis après intégration.

```powershell
$config = Join-Path $env:CI_HOME "monitor.json"
python -B -m ci --config $config scan
python -B -m ci --config $config status
```

Vérifier le job, la référence complète, les deux SHA de la paire avant fusion, le numéro du build dans `url` et `id`. Une inversion du routage doit donner `Invalid admission` sans agent. Pour en faire l’essai sur une pile jetable uniquement, utiliser `python -B -m unittest ci.test_cluster.ClusterTests.test_synchronized_roles_and_lost_acknowledgement`. Si le résultat reste `unknown`, réconcilier la file et le registre avant toute relance.

Pour reprendre après échec, affecter à `$attempt` l’identifiant du parent. Vérifier ensuite le nouvel identifiant et la filiation `parent`. Une pointe modifiée impose un nouveau `scan` et invalide l’accord précédent.

```powershell
python -B -m ci --config $config retry $attempt
python -B -m ci --config $config status
```

Pour chaque tentative retenue, affecter son identifiant à `$attempt`. Comparer les paramètres à `status`, les étapes et motifs à la console puis les empreintes aux preuves relues. La phase `combined` comporte les parents cible puis source en divergence. En avance rapide, la phase source est réutilisée. Pour master, seule la phase source du nouveau build fait foi.

```powershell
python -B -m ci.evidence --config $config --width 120 $attempt
if ($LASTEXITCODE -ne 0) { throw "Unverified evidence" }
$folder = Join-Path $env:CI_HOME "builds/$attempt"
if (Test-Path -LiteralPath "$folder/combined") { $folder = Join-Path $folder "combined" }
$manifest = Get-Content -Raw "$folder/manifest.json" | ConvertFrom-Json
$manifest | Select-Object job,build,attempt,requestedSha,targetSha,testedSha,parents,phase
(Get-FileHash -Algorithm SHA256 "$folder/manifest.json").Hash.ToLowerInvariant()
$package = (Get-FileHash -Algorithm SHA256 "$folder/package.tar").Hash.ToLowerInvariant()
if ($package -cne $manifest.components[0].sha256) { throw "Package digest mismatch" }
$package
```

Comparer l’empreinte du manifeste à `027 qualified <tentative> <empreinte>` dans Jenkins et celle du paquet au `SHA256` du résumé puis à la décision de promotion. Conserver les preuves privées, y compris les refus. La détection sous 60 s, la durée de 30 min, les repères de 4 CPU, 8 Gio de RAM, 10 Gio temporaires et la lisibilité à 80 et 120 colonnes sont des recommandations. Respecter les limites techniques, la concurrence et les contrôles obligatoires.

Avant toute migration, suspendre les admissions, vider ou réconcilier la file et préserver ensemble base, configuration, autorisations, volumes et archives. Suivre la [reprise hors ligne](../../ci/README.md#reprise-hors-ligne) pour restaurer cet ensemble. Ne déplacer un verrou `packed-refs.lock` qu’après identification de son propriétaire et confirmation de son inactivité. La migration permanente relève de #071.
### Distinguer consultation et décision

Avant de migrer un registre v4, effectuer le [contrôle hors ligne des archives](../../ci/README.md#contrôler-les-archives-avant-migration). Une tentative 026 sans premier manifeste exige une intervention explicite et réversible.

Depuis la copie de confiance, utiliser la [procédure du courtier](../../ci/README.md#qualifier-le-paquet-et-décider-localement) avec l’image navigateur approuvée. Le contrôle `package` sert les octets du paquet archivé sur un réseau neuf. Une reconstruction locale par le script UI ne qualifie pas cette archive. Vérifier le SHA-256 du paquet et le passage retenu, notamment `combined/` en divergence.

```powershell
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --width 80 $attempt
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --requirements $attempt | Set-Content -Encoding utf8 "$env:CI_HOME/inspection-inputs.json"
```

Le premier appel lit la tentative, même après échec. Dans le `package.json` du passage retenu, ouvrir `browser.results.cases`. Pour chaque audit incomplet, relever la suite, l’identifiant du cas, l’état `state` et les règles `rules`. Reproduire cet état sur le même paquet et consigner la vérification manuelle selon [la procédure de revue](../../ci/README.md#revue-indépendante). Le deuxième prépare un inventaire privé incomplet. Pour javac, Checkstyle, TypeScript et ESLint, ainsi que pour JetBrains si disponible, recueillir les diagnostics du contenu testé et du parent cible selon la [politique de comparaison](#comparer-les-diagnostics-statiques). Faire contrôler les exports et les mesures par une personne ou un service de confiance indépendant du candidat. Obtenir séparément l’empreinte approuvée du dossier de revue JSON. Une validation locale, un hook ou un historique SonarQube ne remplacent aucun rapport.

Sur l’installation jetable, utiliser [les sondes de qualification](../../ci/README.md#sondes-de-qualification) pour la concurrence avec navigateur. L’option [`--review-seconds`](../../ci/README.md#garder-les-preuves-disponibles-pour-la-revue) laisse le temps de relire le même build dans un second terminal privé. Examiner la trace expurgée et le rapport corrigé avant fermeture. La fenêtre ne fournit pas de bureau interactif. Seules les observations exigées par le plan et non démontrées restent bloquantes. La story 027 accepte les preuves automatiques du paquet pour le focus et le contraste. Le zoom natif est recommandé et le lecteur d’écran n’est pas requis.

Les deux délais partent de l’accusé local d’admission. `queueMs` mesure l’attente jusqu’au démarrage du build Jenkins. `queueToAgentMs` inclut l’attente jusqu’à la prise en charge par l’agent. Si le démarrage précède l’accusé, la mesure correspondante est indisponible.

Après revue indépendante et avant fermeture de Jenkins, exécuter [`--promotion-only` et archiver la sortie complète dans `promotion.txt`](../../ci/README.md#revue-indépendante). Cette commande relit Jenkins, le registre, les références et les preuves sans mettre de déploiement TEST en file. Seul le code 0 avec `Promotion PASS` permet de demander la revue de fusion. `FAIL` signale un contrôle en échec ou une limite dépassée. `BLOCKED` exige une nouvelle collecte ou une vérification des entrées. Après correction, conserver les deux tentatives et consulter chaque identifiant aux largeurs 80 et 120. Seule la commande distincte `--promotion` peut mettre le paquet vérifié en file pour TEST. Vérifier la santé, la version et le bandeau de l’instance active. Un échec conserve la dernière TEST saine. Aucune fusion automatique. Le déploiement personnel nécessite un accord distinct sur la cible, le SHA et l’empreinte.

## Déploiement après intégration

Après chaque fusion dans master, le coordinateur transmet le paquet promu et ses preuves à `iaflow_deployer`. Suivre le [guide de déploiement local](deploiement-local.md). Le bilan distingue fusion, clôture, nettoyage et état réellement servi.

## Capacités propres au cockpit

Les conventions et associations de skills sont définies dans [project.yaml](../../.iaflow/project.yaml).
Consulter `iaflow capabilities`, puis `iaflow plan build`, `iaflow plan test` ou
`iaflow plan deploy` selon le mandat. Les skills de construction, de déploiement
et de reprise appartiennent à ce dépôt. Ne pas les remplacer lors d’une mise à jour
du catalogue. Les commandes de planification ne lancent aucun service.
