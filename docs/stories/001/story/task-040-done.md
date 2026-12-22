# Tâche #040 - Story #001 : Attester la couverture du profil IntelliJ

## Objectif
Attester la couverture du profil IntelliJ et fournir une preuve reproductible sur la révision contrôlée.

## Contexte
- Story #001 : [Projets et actions](../story.md)
- Constats : B18
- Fiche : [B18](../validation/2026-12-20-2006-0aba098/B18.md) — P0
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Aucune
- Référence initiale 0aba098 avec état local. Recontrôler le périmètre avant intervention.

## Prompt
Comparer SDK temurin-25 et niveau du projet, consigner plugins et fin d’indexation, puis exporter Inspect Code avec le profil versionné sur les 121 chemins de la preuve audit2006-ide.json. Vérifier la révision et étendre aux changements récents. Ne fermer aucune instance utilisateur. Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, tests et commits en anglais. Si le constat est infirmé, restituer la preuve sans changement produit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| .idea/inspectionProfiles/Project_Default.xml et .idea/misc.xml | Examiner | Localiser les causes selon les lignes de la fiche et limiter toute correction au mandat. |

### Signatures / Structures
Project Default, JvmTaintAnalysis au niveau WARNING, langage 21.

### Tests à implémenter
Sur copie, injecter une erreur et un avertissement faible puis les retirer. Les deux doivent apparaître puis disparaître. Restituer tous les autres constats sans attendre leur résolution dans cette tâche.

### Critère de fin - tests verts (obligatoire)
Depuis la racine, avec Java 21 et les dépendances locales requises, exécuter les contrôles suivants.

- `.\gradlew.bat build --warning-mode all`

Valider la couverture et la fidélité de l’export au profil actif. Les alertes des fiches dépendantes ne conditionnent pas la clôture de 040. Exiger le code 0 des suites, sans désactivation ni affaiblissement des tests. Après validation et relecture indépendante uniquement, renommer les fichiers de cette tâche en -done.

### Documentation
Consigner la révision, les résultats et les limites dans le reçu de tâche. Décrire le protocole dans docs/guides/workflow.md.
