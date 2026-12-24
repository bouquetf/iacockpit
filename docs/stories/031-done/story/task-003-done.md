# Tâche #003 - Story #031 : Revalider Vitest après intégration du correctif partagé

## Objectif
Vérifier sur le candidat intégré que les mises à jour React de ProjectList se terminent sans avertissement.

## Contexte
- Story #031 : [C2](../story.md), [qualité](../qualite.md)
- Dépend de : Aucune
- Constats : B01
- Priorité : P1
- Responsable : fix_interface
- Relecteur : qa_statique
- Fiche : [B01](../validation/2026-12-23-0255-bf0c614/B01.md)
- Prérequis externe : correctif de la story 026 déjà intégré au candidat 031 par le responsable de l'intégration.

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25 pour Java, Gradle et inspections. Code, exemples, commentaires, tests et commits en anglais. Conserver les libellés existants. Travailler en lecture seule, sans fusion, substitution de fichier, modification de CI ou de référence visuelle. Si le correctif manque ou si le diagnostic persiste, laisser ouvert et prévenir le responsable de 026 par le coordinateur. Ne pas dupliquer la correction.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| web/tests/components.test.tsx | Lire | Six cas autour des lignes 370 à 470 |
| web/src/components/ProjectList.tsx | Lire | Saisie, mutation et sélection |
| web/package.json et web/package-lock.json | Lire | Scripts et versions verrouillées |

### Signatures / Structures
Contrôler `ProjectList: React.FC<ProjectListProps>`, `onSelectProject: (id: string) => void` et `selectedProjectId: string | null`. Vérifier les appels simulés à `projectApi.apiV1ProjectsPost`.

### Tests à implémenter
Rejouer les tests existants sans les modifier. Vérifier trois noms blancs refusés sans envoi, deux noms conservés à la création et à la sélection, puis la saisie verrouillée jusqu'à confirmation avec un seul envoi. Utiliser `build/validation/combo5-web.log` lignes 25 à 456 comme témoin négatif. Les 32 avertissements act doivent faire échouer le contrôle qualité malgré le code 0.

### Critère de fin - tests verts (obligatoire)
1. Identifier le SHA intégré et les empreintes des sources et du verrou. À la racine de sa copie isolée dans le runner hors ligne cbff5ff6 avec dépendances verrouillées, vérifier `node --version` (22.20.0) puis lancer `npm --prefix web test`, `npm --prefix web run check` et `npm --prefix web run lint`. Un passage sous Node 24 seul est insuffisant.
2. Exiger trois codes 0, zéro erreur ou avertissement sur stdout et stderr sans filtre, les 76 tests de référence réussis sous Vitest 4.1.12, aucune régression, suppression, désactivation ou omission.
3. Après revue indépendante des preuves, le coordinateur seul renomme en `task-003-done.md` si tous les critères passent.

### Documentation
Transmettre au coordinateur SHA, empreintes, versions, durées, codes, journaux expurgés et comparaison au témoin. Rapprocher Jenkins du SHA lors de la livraison autorisée sans déclencher de traitement externe. Conserver l'audit intact. Signaler à story-docs après GO la conservation du nom et les limites de la preuve sur composants simulés. Aucune publication ici.
