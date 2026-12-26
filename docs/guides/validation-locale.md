# Planifier une validation locale

Le coordinateur lance le plan depuis la racine du worktree avant la première tâche, après chaque correction, à la réception des preuves et à la reprise. Python 3.13 suffit. La commande ne lance aucun contrôle et ne donne aucun verdict. Le plan complète les [règles du projet](workflow.md). Il conserve les obligations du prompt, des spécialistes, des seuils et du build de confiance.

## Premier inventaire

Enregistrer cet exemple dans un fichier privé `demande.json` hors suivi Git. Les valeurs sont fictives.

```json
{
  "version": 1,
  "risks": ["application", "tracking"],
  "inputs": {
    "application": {"src/example.py": "value = 1\n"},
    "quality": {"rules": "v1"},
    "tracking": {"summary": "first"}
  },
  "dependencies": {"library": "1"},
  "reference": "base-1",
  "command": "check",
  "tools": "checker 1",
  "profile": "local",
  "environment": "windows-x64",
  "unavailable": [],
  "proofs": {},
  "reviewed": null,
  "frozen": false,
  "agreement": true,
  "budget": true,
  "history": [],
  "current": {},
  "measurements": []
}
```

```powershell
python -B tools/validation_plan.py demande.json
python -B tools/validation_plan.py --status
```

L'exemple propose en parallèle `unit`, `links` et `independent-review`. Les preuves externes `runtime` et `publication` manquent. La qualification reste bloquée. Un code 0 indique un calcul ou une opération réussie, même en pause. Un code 2 demande de vérifier le format, la révision ou l'état local avant toute action.

| Risque | Entrées | Rapide | Intégration ciblée | Preuve externe |
| --- | --- | --- | --- | --- |
| application | application, quality | unit | integration | runtime |
| quality | quality | lint | workflow | inspection |
| tracking | tracking, quality | links | documentation | publication |

Ces noms regroupent des obligations. `publication` désigne la preuve externe documentaire, sans action de publication. À la préparation, associer chaque famille aux commandes, outils, installations et rapports effectivement requis dans qualite.md. Déclarer tous les risques directs et indirects. Un risque inconnu ou une liste vide active toutes les lignes avec toutes les entrées. Documenter les exclusions motivées en amont. Pour une obligation extérieure à la matrice, garder le contrôle explicite et une cause ouverte jusqu'à sa résolution. Inscrire dans `unavailable` les identifiants de contrôles privés d'un prérequis. Le plan bloque leur réemploi et expose le travail indépendant.

## Entrées et preuves

En couverture complète (`full`), la portée de chaque preuve inclut tous les groupes et la liste triée des risques déclarés sans doublons. Remplacer un risque inconnu A par B ou vider cette liste impose de renouveler les neuf preuves. L'ordre des risques est sans effet.

Tous les champs de l'exemple sont obligatoires. Utiliser des objets de noms logiques et contenus texte exacts ou empreintes SHA-256 calculées sur les octets réels selon une convention constante. Inclure les suppressions en recalculant le manifeste entier. `{}` atteste une absence connue de fichiers. Utiliser `null` pour un groupe inconnu, des dépendances incertaines ou une métadonnée inconnue. Les contrôles concernés apparaissent dans `unknown` et ne peuvent être réutilisés. Ne jamais substituer une chaîne de remplissage à une valeur inconnue.

La référence, la commande complète ou le manifeste des commandes, les versions, le profil, l'environnement et les dépendances sont communs. Un changement de ces données invalide tous les contrôles. Une modification du bilan seul conserve les tests applicatifs indépendants. Une modification des règles de qualité invalide aussi les consommateurs. L'empreinte `candidate` couvre tous les groupes, les risques et les données communes. Les compteurs et les preuves restent hors de cette empreinte. Travailler sur un instantané immuable, actualiser la demande dès qu'il change et protéger les fichiers locaux. Aucun secret dans les métadonnées ni dans les rapports.

Pour chaque famille, un producteur de confiance applique le [contrat de preuve](../stories/contrat-preuves.md) sur l'instantané du lancement. Il conserve les rapports originaux, vérifie leur provenance, leur exhaustivité et toutes les assertions requises. Il émet uniquement après succès une synthèse JSON UTF-8 à trois champs, `control` égal au nom de la famille, `complete` booléen vrai et `exit` entier nul. Ne jamais reconstituer une preuve passée avec les entrées actuelles. Exemple d'adaptation côté producteur, avec une demande figée au lancement et les octets de la synthèse réellement vérifiée.

```python
from tools.validation_plan import RISKS, SCOPES, plan, snapshot, verified


def record_success(at_launch, risk, control, checked_report):
    assert control in RISKS[risk]
    groups = RISKS if plan(at_launch)["full"] else SCOPES[risk]
    request = snapshot(at_launch, groups, control)
    if request is None:
        raise ValueError("Incomplete snapshot")
    item = dict(proof=request.proof(checked_report), report=checked_report.decode("utf-8"))
    if not verified(request, item):
        raise ValueError("Invalid report")
    at_launch["proofs"][control] = item
```

Reporter ces paires dans `proofs` sous le nom de famille, sans modifier la chaîne `report`. Le plan contrôle la clé complète, le contenu et l'empreinte du rapport. Il ne peut authentifier ni l'opérateur ni ses déclarations. Une preuve externe absente, périmée ou partielle laisse `missing_external` renseigné. Une erreur ou une entrée incertaine exige un nouveau contrôle et interdit toute conclusion positive.

## Relecture et réservation

1. Un auteur par espace. Après stabilisation, exécuter `parallel` sur des entrées en lecture seule et avec des sorties isolées. Conserver le contrôle incrémental. Après avis indépendant favorable seulement, recopier dans `reviewed` l'empreinte effectivement relue. Une correction rend l'ancien avis caduc. Recalculer puis lancer `targeted` après satisfaction des tests rapides et de la relecture.
2. Relire `--status` avant la transition. Le coordinateur seul synchronise chaque nouvel état, y compris toute correction ou suspension, avant de distribuer les demandes. Utiliser la révision attendue, initialement 0. Une fois toutes les preuves acquises, figer le candidat et passer `frozen` à vrai. Synchroniser de nouveau. Conserver la révision rendue avec la demande.
3. Chaque demandeur réserve avec cette même révision et ce même fichier. Exemple de syntaxe pour une révision initiale 0 puis une révision éligible 2, à adapter aux valeurs reçues.

```powershell
python -B tools/validation_plan.py demande.json --sync 0
python -B tools/validation_plan.py --status
python -B tools/validation_plan.py demande.json --reserve 2
```

Seul `action=start` invite à lancer la suite complète sans cache de résultats. `join` renvoie vers l'exécution commune. Vérifier la révision et le candidat avant le lancement et avant d'utiliser les rapports. Une demande périmée doit être abandonnée. Ne jamais lui donner le nouveau numéro. En cas d'interruption, établir d'abord l'arrêt effectif et l'absence de rapport exploitable. Le coordinateur peut alors demander `python -B tools/validation_plan.py demande.json --retry-after-stop 2` avec la révision réservée. Cette action attribue une nouvelle révision et un seul démarrage. Si l'arrêt est incertain, attendre.

Si le candidat réservé perd son éligibilité, `--status` indique `stop_required=true`. Par exemple, après un lancement en révision 1, un retrait de budget synchronisé en révision 2 et son rétablissement en révision 3, `--reserve 3` échoue. Après vérification de l'arrêt et de l'absence de rapport exploitable, le coordinateur confirme avec `--retry-after-stop 3` sur la révision courante. Seule la nouvelle réservation en révision 4 accepte alors les demandes communes.

Le remplacement de A par B conserve l’empreinte de A dans `pending_stops` si sa finale était réservée. `stop_required` concerne uniquement le candidat courant. B peut donc être réservé s’il est éligible. Si A revient après B ou plusieurs remplacements, sa réservation reste bloquée. Par exemple, après le démarrage de A en révision 1, le passage à B en 2 et le retour à A en 3, `--reserve 3` échoue. Une fois l’arrêt de A vérifié et tout rapport exploitable exclu, `--retry-after-stop 3` démarre une seule finale en révision 4 et les autres demandeurs obtiennent `join` avec `--reserve 4`. Cette confirmation laisse intacts les arrêts des autres candidats. Les empreintes restent en attente sans expiration automatique.

Le format interne de l’état passe en version 2. La demande reste en version 1. Un ancien état en première révision sans arrêt en attente est repris en mémoire, avec sa réservation éventuelle, puis converti à la prochaine écriture. Les révisions ultérieures de l’ancien format sont refusées car un remplacement peut avoir effacé une réservation. Suspendre alors les demandes, vérifier l’arrêt de toutes les finales et rapprocher les rapports avant de réinitialiser l’état dans un nouvel espace isolé.

Le verrou système Windows ou POSIX et le remplacement atomique de `build/validation-plan/state.json` coordonnent un seul worktree local. Ni nettoyage du dossier ni modification manuelle pendant les demandes. L'état ne conserve aucun résultat. Il ne surveille pas le disque, les processus, les autres machines ou les corrections non synchronisées. En cas de perte d'état ou de conflit, suspendre, rapprocher les demandes et les preuves puis rétablir une base sûre. La qualification de confiance et les accords de livraison restent obligatoires.

## Reprise et mesures

`current` associe une cause stable à ses faits exploitables, par exemple `{"missing-runtime":{"evidence":[],"actions":["request-runtime"]}}`. `history` contient les objets précédents dans toutes les séries. Consigner chaque tentative avant la suivante. Ne pas utiliser numéros de constats, chemins, dates, captures ou nouveaux noms comme identifiants. Une notification vérifiée ajoute son empreinte dans `evidence`. Une nouvelle intervention réellement possible ajoute une clé dans `actions`. Retirer les causes résolues. Une cause ouverte bloque toujours la finale. Le retour des mêmes faits entraîne `await-new-evidence-or-action`. Attendre une preuve utile ou une action nouvelle sans répéter l'audit. `agreement` et `budget` attestent respectivement les accords requis et le budget restant. Un refus suspend les travaux même après une notification.

Dans `measurements`, fournir au plus une ligne par phase et source. Exemple simulé, en millisecondes sur la même horloge.

```json
[{"phase":"fast","source":"simulated","elapsed":[[0,7],[5,10]],"waiting":[[1,3]],"calls":2,"retries":1,"avoided":3,"tokens":null}]
```

Phases admises `fast`, `review`, `targeted`, `final`. Séparer `observed` et `simulated`. Le temps écoulé inclut l'attente, mesurée séparément. Lorsque les deux mesures sont connues, chaque attente doit tenir dans l'union des intervalles de sa phase. Une attente traversant une interruption de la phase entraîne un code 2. L'union des intervalles donne ici 10 ms. La ligne `cycle` agrège les seules phases fournies sans doubler les chevauchements. Répartir chaque appel, reprise et contrôle évité une seule fois. Utiliser `null` pour une mesure inconnue, y compris pour les intervalles non mesurés.

Exécuter `python -B -m unittest discover -s tools -p test_validation_plan.py`. Trois paires sans préchauffage comparent la même correction de suivi, sans puis avec réemploi. Le nombre de contrôles est simulé. Le temps monotone observé mesure le calcul du plan seul. Ces observations locales ne prédisent aucune durée Jenkins.
