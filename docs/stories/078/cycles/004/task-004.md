# Tâche 004 · Références du mandat

Sur `story/078-replay-4406f0e`, HEAD `73deea8`, base `4406f0e`. Le 2 janvier 2027, a784 (story_realisation, 12 h 20 à 12 h 22, heure locale) a modifié uniquement `cycle.py` et `test_cycle.py` dans `.agents/skills/story-loop-fr/scripts`. Le coordinateur a mis à jour la référence de reprise, le guide du workflow et le dossier 078. Aucun changement de profil. Modèle et coût non communiqués.

## Vérifications

```powershell
python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts
python -B -m unittest discover -s tools -p test_workflow.py
python -B -m unittest discover -s tools -p test_delivery_scope.py
python -B tools/workflow.py --story 078 --missions docs/stories/078/cycles/004/missions.json
```

- Q9 et W7. Défauts observés sur 73deea8 avant correction. Les quatre nouveaux tests portent sur les empreintes des exemples et du plan, le résultat ancien, la story et le prompt facultatif. Le coordinateur confirme 42, 8 et 6 tests réussis, codes 0 en 2,090 s, 0,070 s et 5,979 s sous Windows.
- S2, S6 et R5. Six dépôts Git temporaires sans origine et un marqueur fictif d’environnement. Créer la tâche 001 et son exemple HTTP, démarrer sous mandat, clore les deux à contenu identique. Pour les trois premiers cas, créer 002 et simuler le bilan et la transmission après NO GO. Aucun appel HTTP ni marqueur dans les sorties ou les cycles.
- Q1 et W8. Les deux scripts compilent en mémoire sans avertissement sur master, HEAD et disque. Inspection IDE non confirmée. SHA-256 locaux de cycle.py `ebe1be31b69c628e9611f21a4d6697c3512692c2ced746980105f127e539a4a1` et de test_cycle.py `bddf508edb461a3467b88e4557f51b370bd5f1c6ffaac4e9d4258d875562eb0c`.
- W1, W2 et W5. Treize exigences reliées. Déclarations valides. Aucun changement de parcours applicatif. Les tests CLI ne simulent pas la décision du responsable.
- C6 et C7. L’ancien build reste historique. Requalifier le commit publié et vérifier séparément ses preuves et la promotion.

| Variation | Sur 73deea8 | Avec correction |
|---|---|---|
| Témoin inchangé | Plan 002 créé | Plan 002 créé |
| Référence HTTP supprimée après bilan | Plan 002 créé | Refus sans plan, réussite après restauration |
| Empreinte HTTP remplacée par 64 zéros | Plan 002 créé | Refus sans plan, réussite après restauration |
| Story modifiée, NO GO | PAUSE | PAUSE avec story-changed |
| Story modifiée, GO | RENDRE | Refus sans résultat, RENDRE après restauration |
| Story modifiée, GO avec réserves | RENDRE_AVEC_RESERVES | Refus sans résultat, RENDRE_AVEC_RESERVES après restauration |

Dans les trois premiers cas, vérifier ensuite le refus du doublon, la reprise à plan identique après interruption et la clôture de 002 suivie de GO et RENDRE. Les six scénarios ont réussi sur les octets locaux.

## Relecture et conception

De 12 h 23 à 12 h 24, r784 (story_relecture, lecture seule) a rejoué les 42 tests en mémoire avec Git simulé, vérifié les deux empreintes et le diff et comparé six altérations de référence HTTP entre les deux versions. Avis favorable pour les deux corrections, la compatibilité manuelle et les guides. Les autres suites et les dépôts réels sont des contrôles du coordinateur.

Q6. Le calcul des transitions est partagé entre bilan et reprise. Le contrôle des exemples vérifie la cohérence des renommages. L’empreinte du plan JSON permet aussi de détecter une substitution du nom initial qui aboutirait au même nom final. Le coordinateur a confirmé séparément que la mise en forme JSON est acceptée et que la modification du champ audits ou la perte de référence HTTP est refusée. Aucune nouvelle dépendance. Ces contrôles supposent que les pièces du bilan sont conservées dans un espace fiable.
