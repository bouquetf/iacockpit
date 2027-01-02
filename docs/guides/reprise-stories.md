# Reprendre une story sur le poste du coordinateur

Le coordinateur vérifie les attentes inscrites l’une après l’autre. Il attend
cinq minutes après chaque passage. Une mission peut donc retarder la suivante
jusqu’à une heure, en plus des contrôles. Il ouvre une session Codex locale uniquement pour un
travail disponible et réservé. Le suivi Docker et les rappels distants ne
reçoivent ni accès au compte Codex ni nouveau droit de livraison.

## Préparer le poste

Partir du dépôt de confiance avec Python 3.13, Git, IAFlow 0.10 et une CLI
Codex locale authentifiée. Vérifier les sources de
[resume_story.py](../../tools/resume_story.py) et
[resume_worker.py](../../tools/resume_worker.py) avant de les copier dans
un répertoire privé hors Git. N’autoriser que le compte du coordinateur à
écrire dans ce répertoire. Ne pas le monter dans un banc ou un conteneur.
Le compte local et la configuration du dépôt doivent être de confiance.

Dans ce dossier, créer `rules.json` avec une liste des attentes déjà
autorisées. Vérifier leurs identifiants dans `iaflow dashboard status --json`.
Exemple fictif avec une dépendance et une attente externe.

```json
[
  {"run":"demo-a","story":"079","cycle":"001","revision":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","wait":"reader-required","dependency":"075"},
  {"run":"demo-b","story":"075","cycle":"001","revision":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb","wait":"external-check","dependency":null}
]
```

Le SHA est celui de la session suivie. Un changement de cycle, de révision
ou d’attente nécessite une nouvelle vérification du mandat. Conserver une
seule règle par story. Ne pas ajouter de commande, chemin, jeton ou consigne.
Pour retirer une règle, la supprimer de la liste par remplacement atomique.
Cette opération ne rappelle pas un agent déjà lancé.

## Vérifier et démarrer

Depuis la racine du dépôt, contrôler d’abord l’éligibilité sans réserver.
Adapter les deux chemins à l’installation locale. Le lanceur attend le
binaire Codex natif. Le poste doit rester allumé et avoir accès au dépôt.

```powershell
$homeDir = "$HOME\.iacockpit-ci\story-resumption"
$codexExe = "C:\chemin\vers\codex.exe"
python -I -B "$homeDir\resume_story.py" check --home $homeDir
python -I -B "$homeDir\resume_worker.py" --home $homeDir --codex $codexExe --watch
```

Sans `--watch`, le lanceur effectue un seul passage et peut déjà lancer
un agent. N’exécuter qu’un coordinateur par registre. Une session locale
Codex peut consommer le quota du compte. Aucun démarrage au redémarrage du
poste n’est installé par le script.

Pour une dépendance, vérifier la même pointe Git sur GitHub et dans le dépôt
local. Le lanceur peut rafraîchir la référence distante de master sans
changer de branche. Le dossier archivé doit être présent sur ce SHA. Pour
la #075, contrôler aussi le lecteur par paire et le paramètre `operator`
de `observe_batch`. La reprise n’autorise ni fusion ni déploiement.

Pour une cause externe, le responsable vérifie d’abord la preuve attendue.
Il enregistre ensuite une phase `resume.ready` de type `phase.changed` sur
le même run, la même story, le même cycle et la même révision. Renseigner
`causationId` avec l’identifiant exact de l’attente `wait.external`.
Ce signal doit être le dernier événement, l’attente levée et aucune décision
en cours. La lecture Docker de la #075 ne lève pas sa certification stricte.
Ne jamais produire ce signal sur la seule foi d’un rappel ou d’une réponse.

## Contrôler et suspendre

Consulter `status.json` dans le dossier privé. Vérifier le PID et la fraîcheur
de `updated` (secondes Unix), puis les états par story. Un passage long peut
correspondre à un agent actif. La limite d’attente du lanceur est d’une heure
par agent. Consulter aussi la session locale et les preuves de la story.

Si les règles sont illisibles, le lanceur bloque tout nouveau départ. Tant que
le registre reste lisible, les réservations ouvertes restent visibles dans
`status.json` avec le diagnostic global `coordinator/check-inputs`. La commande
`check` renvoie le code 2. Parcourir tout le tableau `results`, même avec
`--story`, car le diagnostic `request_failed` peut accompagner la réservation
de la story demandée. Si le registre est aussi illisible, la seule erreur
globale ne permet pas de conclure que la file est vide.

| État | Action |
|---|---|
| `waiting` | Laisser le prochain passage vérifier le prérequis. |
| `blocked` | Examiner le motif et les preuves avant de poursuivre. |
| `ready` | Le contrôle est favorable. La réservation reste à faire. |
| `claimed` | La réservation est acquise. Contrôler le travail réel de l’agent. |
| `reserved` | Rapprocher la réservation des missions et de leurs résultats avant toute reprise. |
| `completed` | L’agent a déclaré son travail terminé. Vérifier les preuves et les décisions de livraison séparément. |

Le registre `state.sqlite` conserve une réservation unique par run, story
et événement d’attente. Seul le processus qui a obtenu le jeton peut
enregistrer une issue avec `finish`. Une interruption ambiguë conserve la
réservation. Ne pas supprimer le registre, rejouer une attente ou déclarer
un succès pour lever un blocage. Conserver les preuves, vérifier que l’ancien
agent est arrêté et rapprocher l’état avant de modifier le plan.

Créer le fichier vide `STOP` dans le dossier privé pour arrêter le lanceur
au prochain contrôle. Cette action laisse finir un travail déjà lancé.
Vérifier l’arrêt du processus avant de retirer ce fichier et de redémarrer.
Un arrêt n’annule aucune décision et ne supprime aucune preuve.
