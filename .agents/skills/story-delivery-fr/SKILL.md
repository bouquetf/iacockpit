---
name: story-delivery-fr
description: Préparer les preuves et une proposition de PR après validation sans lancer de mise en production.
---

# Revue avant PR

Vérifier le dernier résultat et le bilan de la story. Exiger un GO compatible avec les tâches restantes et [story-docs](../story-docs/SKILL.md) pour les changements visibles. Charger story_release et qa_trace. Rapprocher base, diff et SHA testé. Si des fichiers ont changé, invalider et rejouer les contrôles affectés. Consolider critère, scénario, test, résultat, version, guide et réserves dans la proposition de PR. Distinguer preuves locales sur arbre modifié et preuves du commit exact sur clone propre. Ne pas inclure de chemins personnels ni de secrets.

Vérifier la politique du plan et les preuves par outil selon la [grille](../validation-workflow-fr/references/qualite.md). Sans version, maintenir la règle stricte. Avec `regressions-v1`, rejouer la comparaison pour le candidat combiné propre avec `--combined --target <SHA-parent-cible>`. Exiger le code 0 et les autres contrôles obligatoires. Suspendre toute livraison sur preuve manquante ou régression.

Appliquer [commit-message](../commit-message/SKILL.md). Proposer des lots ciblés. Ne faire de commit, push ou ouverture de PR que sur demande correspondante, puis contrôler le SHA réellement publié. Revalider le résultat combiné avant fusion. L’approbation humaine, l’exploitation et la production restent hors du workflow automatique.
