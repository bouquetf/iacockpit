---
name: story-quality-fr
description: Choisir les contrôles du projet au cadrage, vérifier une tâche, puis consolider les preuves de validation et de livraison.
---

# Choisir le bon contrôle au bon moment

Appliquer les instructions des profils dans .codex/agents. Sur un client sans délégation, réaliser des passes distinctes et signaler la limite. Appliquer la [grille de qualité](../validation-workflow-fr/references/qualite.md) aux technologies présentes.

## Cadrage avant découpage et avant cycle

Avant la première tâche, utiliser le [plan local](../../../docs/guides/validation-locale.md) avec `python -B tools/validation_plan.py demande.json`. Établir la matrice des prérequis, isoler les preuves externes manquantes et consigner le travail indépendant possible. En cas de risque inconnu, couvrir toutes les familles. Le coordinateur synchronise chaque transition avec `--sync` et la révision attendue. Le plan ne remplace aucun contrôle obligatoire.

1. Confier à qa_readiness la matrice critère, nominal, erreur, preuve, bloquant. Confier à qa_strategy l’inventaire réel des manifestes, scripts, versions, consommateurs et risques. Vérifier les commandes et les dépendances disponibles localement et dans les conteneurs. Seule l’absence de moyen de vérifier une obligation bloque. Vérifier les correspondances entre spécification, critères, tâches et preuves, y compris si un découpage existe déjà.
2. Selon le projet examiner tests unitaires, contrats, base et migrations, analyse statique, dépendances, secrets, accessibilité, performances et retour arrière. Activer les contrôles sur les changements directs ou indirects. Exemple pour IA Cockpit, un changement API active le client web et les parcours affectés. Pour un autre projet retenir ses propres outils et documenter les équivalences. Ne pas imposer Gradle à un projet sans Java. Ne pas dégrader les exigences explicites.
3. Si un outil manque, comparer d’abord l’existant à une solution locale reproductible, préciser versions, coûts, licences, sorties réseau et isolation. Proposer au responsable fix_outillage une tâche de configuration et un test montrant qu’un défaut est détecté. L’intégrer via tasks-fr si la réalisation est autorisée. En audit rester en lecture seule.
4. Dans la préparation consigner les décisions dans docs/stories/NNN/qualite.md. Dans une boucle figer une copie dans le dossier du cycle, ou restituer en mémoire pour un audit seul. Ne pas écraser les choix humains. Distinguer indispensable, facultatif et non applicable motivé. Reporter les nouvelles idées hors périmètre au backlog, sauf régression démontrée.

## Incrément avant clôture

Faire intervenir qa_increment après l’auteur, en parallèle de la relecture indépendante quand les entrées sont figées et les sorties isolées. Exécuter tests ciblés, compilation et lint du composant. Java avec le wrapper Gradle et JDK 25, utiliser compileJava et checkstyleMain, ajouter compileTestJava et checkstyleTest si tests touchés. Web avec npm run check et npm run lint depuis web puis tests ciblés. Pour une évolution de workflow exécuter ses tests Python. Vérifier le contrat dès une modification API et les migrations sur une base jetable. Tester le clavier dès un changement de navigation. Un échec requis empêche la clôture. Consigner dans le reçu la commande, le résultat et les limites.

## Story et livraison

Pour `errors-v1` (ajouter `--policy errors-v1`) ou `regressions-v1`, avant de relancer une comparaison locale, exécuter `python -B tools/validation_summary.py --target <base> --reports <référence> <candidat>` selon le [guide](../../../docs/guides/workflow.md#synthèse-locale-des-comparaisons). Répéter `--reports` pour chaque outil requis dans l’ordre du plan. Après correction renouveler les rapports affectés et toute preuve incertaine, puis transmettre uniquement le JSON expurgé aux agents. Conserver les mesures par phase et justifier chaque contrôle non applicable. En attente inchangée, suspendre toute nouvelle mission et tout cycle. Le build de confiance vérifie une fois l’ensemble des contrôles du candidat final sans cache local. Un échec obligatoire ou une preuve requise incomplète bloque la livraison malgré tout succès antérieur.

En validation complète, commencer par les diagnostics rapides, puis les suites complètes et le packaging, et enfin les parcours isolés et inspections. Ne pas répéter des contrôles déjà prouvés pour le même contenu et le même environnement. Conserver les preuves indépendantes après un échec. Avant verdict confier à qa_trace la matrice finale. Avant PR, appliquer [story-delivery-fr](../story-delivery-fr/SKILL.md) pour rattacher les preuves au commit réel.
