# Exigences de #082

La [tâche 001](../../story/task-001-done.md) couvre les obligations du
[référentiel](../../../../specification/exigences-non-fonctionnelles.md) et les
[contraintes CI](../../../../specification/ci-cd-locale.md#contraintes-vérifiables).
Les critères renvoient à la [matrice de preuves](qualite.md).

| Portée | Exigences | Vérification prévue |
|---|---|---|
| CA1–CA2, directe | NFR-S-002, NFR-S-004, NFR-S-006 | Vérifier provenance, version, empreintes et résultat. Utiliser un dépôt synthétique sans clé, répertoire hôte ni socket Docker. Rechercher un marqueur fictif dans les rapports de succès et d’échec. |
| CA2–CA3, directe | NFR-R-004, NFR-Q-001, NFR-Q-006, NFR-Q-009 | Reproduire le défaut avec Git absent, vérifier le refus explicite puis le succès après correction. Comparer compilation et diagnostics. Relire SOLID, DRY, KISS et YAGNI. Une sonde unique suffit. |
| CA3–CA4, directe | NFR-C-006, NFR-C-007, NFR-C-008 | Rapprocher révision, parents, job, tentative, image et paquet. Refuser les preuves absentes ou substituées. Relire le diagnostic après arrêt du runner. |
| CA3–CA4, qualification | NFR-C-002, NFR-C-003, NFR-C-010, NFR-C-011 | Vérifier les intervalles, au plus une exécution par branche et deux sur le cluster. Vérifier la séparation des réseaux et volumes et comparer les inventaires avant et après nettoyage. Réutiliser les preuves valides des mécanismes inchangés si le protocole le permet. |
| CA1–CA4, processus | NFR-W-001, NFR-W-002, NFR-W-004, NFR-W-005, NFR-W-007, NFR-W-008 | Relier la spécification au test et au résultat. Cibler la tâche puis qualifier la suite applicable. Réutiliser les résultats à entrées et environnement identiques. Garder les explorations hors des blocages. |

C1 (détection en moins de 60 s hors arrêt), C4 (30 min cumulées, reprises
comprises), C5 (ressources) et S5 (analyse des dépendances) restent des
recommandations. Relever les écarts. Aucun nouveau seuil. Les droits métier,
l’interface, l’API, la persistance et la reprise de l’application ne changent
pas. Conserver les tests navigateur existants sans nouvelle recette manuelle.
