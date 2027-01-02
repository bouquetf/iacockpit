# Contrôles de la story 078

Les critères C1 à C4 suivent l’ordre de la [story](story.md). La [tâche 001](story/task-001-done.md) introduit le mandat. La tâche 002 complète l’inventaire et vérifie à nouveau les critères sur le même parcours. Le [premier audit](validation/20270102-032315-0b2493b/index.md) décrit les contrôles historiques. Le [reçu de correction](cycles/002/task-002.md) consigne les résultats de la nouvelle passe.

La tâche 003 protège les tâches terminées dès le lancement. Le [reçu 003](cycles/003/task-003.md) complète les contrôles C2 et C3, en particulier Q9 et R5, par la comparaison entre une vraie création et les dérives de l’inventaire initial. Les preuves de qualification restent propres à chaque révision.

La tâche 004 complète C2 et C3 après la revue de la [PR #103](https://github.com/bouquetf/iacockpit/pull/103). Reproduire sur `73deea8` la perte de référence HTTP après transmission et les bilans positifs sur une story modifiée. Prouver le refus sans nouvelle écriture, la restauration et la compatibilité manuelle. Pour C4, vérifier les nouvelles tentatives sur la tête corrigée.

| Exigence du référentiel | Critère et méthode de vérification pour les quatre tâches |
|---|---|
| [NFR-S-002](../../specification/exigences-non-fonctionnelles.md#nfr-s-002) | C2 et C3. Rechercher un marqueur fictif d’environnement dans les fichiers et sorties après réussite et refus. Le texte de l’objectif est public, comme indiqué dans le [guide](../../guides/workflow.md#quand-demander-une-décision). |
| [NFR-S-006](../../specification/exigences-non-fonctionnelles.md#nfr-s-006) | C2. Utiliser un dépôt Git temporaire sans origine, des données synthétiques et des exemples lus en octets sans appel HTTP. |
| [NFR-R-005](../../specification/exigences-non-fonctionnelles.md#nfr-r-005) | C2 et C3. Interrompre la seconde tentative après création du plan. Vérifier sa reprise à l’identique, le refus d’un doublon et la restitution finale. |
| [NFR-Q-001](../../specification/exigences-non-fonctionnelles.md#nfr-q-001) | C2. Comparer les diagnostics Python de la base et des deux scripts modifiés. Distinguer une inspection IDE indisponible d’un résultat sans erreur. |
| [NFR-Q-006](../../specification/exigences-non-fonctionnelles.md#nfr-q-006) | C1 à C4. Relecture indépendante du découpage, des contrôles partagés, de la simplicité et des dépendances. |
| [NFR-Q-009](../../specification/exigences-non-fonctionnelles.md#nfr-q-009) | C2. Reproduire sur `f9afd83` la reprise indue après modification HTTP. Vérifier ensuite le refus sans nouveau plan et la reprise à contenu rétabli. |
| [NFR-W-001](../../specification/exigences-non-fonctionnelles.md#nfr-w-001) | C1 à C4. Les changements concernent la CLI, les consignes et les preuves. Aucun écran, service, stockage applicatif ou contrat HTTP modifié. Pas de recette manuelle du produit. |
| [NFR-W-002](../../specification/exigences-non-fonctionnelles.md#nfr-w-002) | C1 à C4. Vérifier les déclarations par `tools/workflow.py --story 078`, puis rapprocher chaque assertion des résultats. |
| [NFR-W-005](../../specification/exigences-non-fonctionnelles.md#nfr-w-005) | C1 à C4. Relire les assertions pour la CLI et les procédures pour les décisions humaines. Ne pas demander une seconde démonstration déjà couverte. |
| [NFR-W-007](../../specification/exigences-non-fonctionnelles.md#nfr-w-007) | C2 à C4. Tester la régression, puis la boucle, le workflow et le classement de livraison. Vérifier séparément les suites Jenkins du candidat publié. |
| [NFR-W-008](../../specification/exigences-non-fonctionnelles.md#nfr-w-008) | C1 à C4. Comparer les empreintes des fichiers testés. Tout changement de révision exige de nouvelles preuves de livraison. |
| [NFR-C-006](../../specification/exigences-non-fonctionnelles.md#nfr-c-006) | C4. Dans le dossier de revue de la [PR #102](https://github.com/bouquetf/iacockpit/pull/102), rapprocher cible, tête, parents, pipeline, tentatives et empreintes des exports. |
| [NFR-C-007](../../specification/exigences-non-fonctionnelles.md#nfr-c-007) | C4. Contrôler le rejet d’une substitution et le blocage sans reçu. La tentative `60fd25ca` sur `f9afd83` a confirmé ces deux refus. Les contrôles de promotion du nouveau candidat restent à établir après publication. |
