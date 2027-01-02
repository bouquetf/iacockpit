# Tâche 003 · Contrôle des tâches terminées

Sur `story/078-human-decisions`, HEAD `5b399bb`, base `7eb046a`. Le 2 janvier 2027, a783 (story_realisation, 11 h 41 à 11 h 45, heure locale) a modifié uniquement `cycle.py` et `test_cycle.py` dans `.agents/skills/story-loop-fr/scripts`. Le coordinateur a mis à jour la référence de reprise, le guide du workflow et le dossier 078. Les deux premiers cycles restent inchangés.

## Vérifications de la [matrice](../../non-fonctionnel.md)

```powershell
python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts -k completed_task -v
python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts
python -B -m unittest discover -s tools -p test_workflow.py
python -B -m unittest discover -s tools -p test_delivery_scope.py
python -B tools/workflow.py --story 078 --missions docs/stories/078/cycles/003/missions.json
git diff --check
```

- Q9, W5 et W7. Avant correction, les sept nouveaux tests produisaient quatre échecs et trois erreurs, code 1. Les quatre dérives autorisaient un plan. Après correction, sept succès inclus dans les 38 tests de boucle. Le coordinateur a obtenu 38, 8 et 6 succès en respectivement 1,999 s, 0,090 s et 6,420 s, codes 0. Python 3.13, droits de création de dossiers temporaires sous Windows.
- S2, S6 et R5. Cinq dépôts Git temporaires sans origine, chacun avec un commit vide, 001 terminée et 002 ouverte. Lancer `debut 001 --mandat "Check workflow"`, clore 002 sans modification, appliquer la variation et lancer `bilan 001 --audit first` sur un NO GO. Après transmission, demander `debut 001 --poursuivre 001`. Le marqueur d’environnement synthétique est absent des résultats, des sorties de poursuite et des fichiers de cycle. Les cinq scénarios correspondent aux résultats attendus.
- Q1 et W8. Compilation en mémoire des deux scripts sur master, HEAD et disque sans erreur ni avertissement. Inspection JetBrains non confirmée. Empreintes des octets locaux ci-dessous.
- W1 et W2. Contrôle du workflow et du diff réussi. Les 13 exigences sont reliées à la story et aux tâches. Aucun changement de parcours applicatif.
- C6 et C7. Classement testé. La qualification de livraison et la décision de promotion nécessitent la nouvelle paire publiée. Aucun résultat de livraison repris.

| Variation avant bilan | Décision et résultat de la poursuite |
|---|---|
| Créer 003 | CONTINUER, code 0, plan limité à 003. Reprise après interruption à plan identique. Clôture de 003 puis GO et RENDRE. |
| Rouvrir 001 seule | PAUSE, 001 absente des créations, code 1, aucun plan 002. |
| Modifier le texte de 001 et créer 003 | PAUSE, code 1, aucun plan 002. |
| Supprimer 001 et créer 003 | PAUSE, code 1, aucun plan 002. |
| Ajouter directement 004 terminée et créer 003 | PAUSE, code 1, aucun plan 002. |

| Fichier | SHA-256 |
|---|---|
| cycle.py | `e4cb612f86b8ae2d9aea74662b3c6de9ca2ca68e627d308db24e89326c2447eb` |
| test_cycle.py | `457e39f10103ea9b85f82d017836d512aef3174a4c3fd7e0b6ef149a191443e2` |

## Relecture et clôture

r783 (story_relecture, 11 h 44 à 11 h 46) a rendu un avis favorable sur les mêmes empreintes. En mémoire, quatre dérives reproduites sur HEAD sont refusées avant bilan sur le correctif. Quatre dérives après bilan sont également refusées. La reprise stable conserve les octets du plan. Les 112 plans historiques examinés comportent `terminees`. Un ancien plan sans empreintes permet toujours la voie manuelle, sans hériter du mandat.

Q6 satisfait. La collecte est séparée de la comparaison (SOLID), une règle commune vérifie les deux transitions (DRY), la comparaison porte directement sur les dictionnaires (KISS) et aucune dépendance supplémentaire n’est introduite (YAGNI). Profils prévus sans substitution. Modèles et coûts non communiqués. Le prompt devient `task-003-done.md` à contenu constant, sans exemple associé.
