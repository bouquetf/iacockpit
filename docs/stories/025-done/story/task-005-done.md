# Tâche #005 - Story #025 — Inspecter la pile Jenkins et son adaptateur

## Objectif
Reprendre Q01 sur un projet indexé correspondant au worktree. Confirmer SDK, plugins, profil Project Default, fichiers et empreintes. Ne fermer aucune instance, ne modifier ni profil, ni sources.

## Contexte
- [Story #025](../story.md), cycle 004, base 8661456 et contenu local final de ci/.
- [Fiche Q01](../validation/20261222-2133-8661456/Q01.md)
- Blocage externe : 21 fichiers introuvables sur 21 lors du dernier contrôle. Attendre une instance dédiée indexée sur .worktrees/025 ou un export Inspect Code équivalent. Aucune reprise automatique.
- Constats : Q01
- Priorité : P1
- Responsable : fix_outillage
- Relecteur : qa_statique
- Dépend de : Tâche #003, Tâche #004, Tâche #006, Tâche #007, Tâche #009
- Alignement sur [la conception](../cycles/004/conception.md), [la qualité](../cycles/004/qualite.md) et [CI-1](../cycles/004/non-fonctionnel.md).

## Prompt
Lire [ADR 002](../../../architecture/adr-002-jenkins-local.md), [conception](../cycles/004/conception.md), [qualité](../cycles/004/qualite.md) et [CI-1](../cycles/004/non-fonctionnel.md). Appliquer AGENTS.md et CONTRIBUTING.md. Code, tests, commentaires et commits en anglais. Aucun commit ni renommage par l’auteur. Ne jamais utiliser un environnement personnel.

### Fichiers concernés
Inspection de ci/ (Python, Compose, Jenkinsfile, configuration, scripts et tests). Preuves sous build/validation/.

### Signatures / Structures
Contrat v1, dépôt logique, ref complète, SHA immuable, tentative, parent éventuel. Le pipeline reçoit les métadonnées validées. Préserver la traçabilité du prototype. Les scénarios des anciennes fiches s’appliquent aux composants de remplacement.

### Tests à implémenter
Depuis la racine du worktree, relever git rev-parse HEAD et git ls-files --cached --others --exclude-standard -- ci/. Comparer les empreintes SHA-256 de chaque fichier à celles du contenu inspecté. Confirmer racine, indexation complète, SDK, plugins et profil Project Default versionné. Préserver les écarts locaux .idea.

Interroger get_file_problems avec projectPath absolu du worktree, filePath relatif et errorsOnly=false pour chaque entrée, notamment ci/registry.py et ci/jenkins/Jenkinsfile. Accepter un export équivalent avec couverture démontrée. Exiger zéro erreur et zéro avertissement, même faible. Un chemin introuvable, une empreinte divergente, une sévérité inconnue ou un export vide sans preuve de couverture bloque la clôture. Conserver inventaire, empreintes et compteurs horodatés et expurgés sous build/validation/.

### Critère de fin - tests verts
Sur ce même contenu, avec Python 3.13, Git, Docker Linux et Compose, utiliser une pile jetable. À la racine, python -m compileall -q ci et python -m unittest discover -s ci -v, puis docker compose -f ci/compose.yaml config -q. Codes 0 et aucune régression. Isoler les ressources par projet Compose et nettoyer uniquement celles du test. Fournir preuves et limites au relecteur. Aucun test supprimé, désactivé ou sauté. Seul le parent peut renommer en task-005-done.md après contrôles verts et relecture indépendante.

### Documentation
Expliquer les effets et limites en français dans le guide technique si le périmètre le permet et les transmettre à story-docs. Aucun changement de documentation fonctionnelle avant GO.
