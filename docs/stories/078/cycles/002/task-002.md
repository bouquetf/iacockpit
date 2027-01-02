# Tâche 002 · Inventaire HTTP et traçabilité

Sur `story/078-human-decisions`, HEAD `f9afd83`, base `7eb046a`. Le 2 janvier 2027, a782 (story_realisation, 11 h 05 à 11 h 09, heure locale) a modifié uniquement `cycle.py` et `test_cycle.py` dans `.agents/skills/story-loop-fr/scripts`. Le coordinateur a mis à jour la référence de reprise, le guide du workflow et le dossier 078. Aucun changement de parcours applicatif.

## Contrôles de la [matrice](../../non-fonctionnel.md)

Commandes exécutées depuis la racine avec Python 3.13.7. Les tests isolés ont utilisé les droits de création de dossiers temporaires de Windows après refus du bac à sable.

```powershell
python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts -k http_example -k legacy_inventory
python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts
python -B -m unittest discover -s tools -p test_workflow.py
python -B -m unittest discover -s tools -p test_delivery_scope.py
python -B tools/workflow.py --story 078 --missions docs/stories/078/cycles/002/missions.json
git diff --check
```

- Q9, W5 et W7. Les quatre premiers cas ciblés échouaient avant correction (code 1) et passent après (code 0). Le test des exemples ouverts et terminés vérifie l’absence de cycle 002 après chaque refus et accepte les octets rétablis. Six tests ajoutés au total, inclus dans les 31 tests de boucle. Le coordinateur obtient 31, 8 et 6 succès en respectivement 2,209 s, 0,155 s et 9,051 s, codes 0. Les tests couvrent aussi le GO incohérent et le retour au mode manuel.
- S2, S6 et R5. Deux dépôts temporaires avec un commit vide et une tâche synthétique. Après `debut 001 --mandat "Check API examples"`, audit NO GO, `bilan 001 --audit first` et transmission, modifier le chemin HTTP puis lancer `debut 001 --poursuivre 001`. Refus pour inventaire modifié, aucun plan 002. Dans le cas stable, quitter après création du deuxième plan puis lancer `debut 001`. Plan identique octet par octet, tentative 2, doublon refusé sans cycle 003. Renommer la tâche et son exemple, conclure sur GO, résultat RENDRE. Le marqueur synthétique placé dans une variable d’environnement est absent des sorties de reprise, de refus et de fin ainsi que des fichiers des deux cycles. Les deux scénarios passent, code 0. Le texte saisi dans le mandat est conservé.
- Q1 et W8. Compilation en mémoire des deux scripts sur master, HEAD et disque, zéro erreur ou avertissement. Empreintes SHA-256 des octets locaux ci-dessous. Inspection IDE non confirmée.
- W1 et W2. Le contrôle des missions et des liens retourne 0 pour 13 exigences. Les deux prompts correspondent à leurs plans respectifs en lisant la tâche 001 sur `f9afd83` et la tâche 002 sur disque. Le contrôle du diff retourne 0.
- C6 et C7. Les tests de classement passent. La paire corrigée exige sa propre qualification et son propre contrôle de promotion. Aucun résultat de livraison réutilisé.

| Fichier | SHA-256 |
|---|---|
| cycle.py | `64d074739b28d5aa1ea57ac4ccc1f47520b78cb2a63a20aa4ba294dfa9a484cf` |
| test_cycle.py | `4b0d840a1082fcd0bca7f4df3f69294159f13511bfa501d28bf0eabb3e6b484c` |

## Relecture et clôture

r782 (story_relecture, 11 h 08 à 11 h 10) a rendu un avis favorable. Sur les mêmes empreintes, ses vérifications en mémoire ont confirmé le refus des huit dérives auparavant acceptées, les huit restaurations et les 24 comparaisons du premier cycle. Q6 satisfait. La collecte est séparée de la comparaison (SOLID), l’inventaire est commun (DRY), la comparaison des dictionnaires reste directe (KISS) et aucune dépendance supplémentaire n’est introduite (YAGNI).

Les profils prévus ont été utilisés sans substitution. Modèles et coûts non communiqués. Le prompt devient `task-002-done.md` à contenu constant. Aucun exemple associé à cette tâche de développement.
