# Tâche #011 - Story #025 : Lire la pointe pendant le compactage Git

## Objectif
Garantir que deux scans d’une pointe stable B produisent une seule admission pour B pendant le compactage. Lever le diagnostic faible sur le chemin facultatif.

## Contexte
- [Story #025](../story.md), C2 et C5, base 8661456 et incrément local.
- [Fiche B05](../validation/20261222-2321-8661456/B05.md) et [Fiche Q02](../validation/20261222-2321-8661456/Q02.md)
- Constats : B05 Q02
- Priorité : P0
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Contrôle complémentaire obligatoire : qa_statique pour Q02
- Dépend de : Aucune
- Relire la [conception](../cycles/005/conception.md), la [qualité](../cycles/005/qualite.md), [CI-1](../cycles/005/non-fonctionnel.md) et la [spécification](../../../specification/ci-cd-locale.md). Réserver l’inspection globale finale à la tâche 005.

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Écrire code, commentaires, exemples de code, tests et messages de commit en anglais. Aucun commit ni renommage par l’auteur. Préserver les travaux locaux et les tâches antérieures.

Reproduire séparément l’admission de A et le diagnostic PyUnresolvedReferencesInspection sur is_dir (ligne 103, export cycle5b). Après constat d’absence du fichier libre, consulter une valeur compactée fraîche. Si les métadonnées changent, borner la reprise et refuser une lecture incertaine sans soumettre une valeur périmée. Préserver la priorité de la référence libre, la casse exacte, le refus des liens et jonctions et l’isolation des erreurs par branche. Aucun chargement de configuration Git, écriture sur le clone observé ou lancement de code candidat.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/source.py | Modifier | Lire la référence en lecture seule et expliciter le cas absent |
| ci/test_ci.py | Modifier | Ajouter la régression dans MonitorTest |

### Signatures / Structures
`child(directory, name)` peut renvoyer None. Garantir un chemin présent avant chaque appel à is_dir dans `read_ref(git, ref, packed)`. Adapter ensemble les appels internes si nécessaire. Préserver `revisions(config, on_reject=report_rejection)` qui fournit des couples ref et SHA à `scan(registry)` dans ci/service.py.

### Tests à implémenter
1. Dans MonitorTest, préparer des métadonnées temporaires pour refs/heads/main avec A compacté et B libre (40 a et 40 b respectivement). Intercepter la première lecture de packed_refs. Après lecture de A, publier B dans packed-refs puis retirer le fichier libre avant de rendre l’ancien instantané. Garder ce scénario déterministe si l’ordre de lecture change en déclenchant alors le compactage avant la recherche du fichier libre.
2. Appeler deux fois scan, la seconde sans interception. Simuler le transport Jenkins et inspecter Registry.history() et les paramètres transmis. Exiger B dès le premier scan, une seule réservation et un seul POST pour B au total, aucune trace de A.
3. Vérifier les cas libre seul, compacté seul avec chemin absent, référence symbolique ou illisible à côté d’une branche valide et absence de mutation par l’observateur. Comparer les inspections avant et après sur source.py. Faire confirmer séparément la disparition du diagnostic par qa_statique avant clôture.

### Critère de fin - tests verts
Depuis la racine du worktree avec Python 3.13, Git, Docker Linux et Compose, utiliser exclusivement les projets jetables de la suite. Nettoyer uniquement leurs ressources. Conserver la reproduction initiale puis exiger le succès sur le même état final.

1. `docker compose -f ci/compose.yaml config -q`
2. `python -m compileall -q ci`
3. `python -m unittest ci.test_ci.MonitorTest -v`
4. `python -m unittest discover -s ci -v`

Exiger codes 0 sans saut, suppression, désactivation ou régression. Inspecter les fichiers concernés sur copie indexée identique avec PyCharm 2026.3.2, SDK 3.13 et profil Project Default de HEAD inchangé. Zéro erreur ou avertissement, même faible, sans masquage. Archiver sous build/validation/ les preuves expurgées et datées, versions, empreintes SHA-256, compteurs, sorties et limites. Une couverture non établie bloque la clôture.

Préserver les seuils CI-1 avant bascule sur pile jetable avec `python -B -m ci measure` après les modifications, preuves identiques réutilisables. Après échauffement, trois paires, détection sous 60 s hors arrêt, une exécution par branche et deux au total au maximum, budget cumulé de 1 800 s vérifié en accéléré. Aucun doublon, perte, accès interdit ou secret exposé.

Seul le parent peut renommer en task-011-done.md après contrôles verts et relecture indépendante avec confirmation de qa_statique.

### Documentation
Préciser la limite de l’observation des pointes remplacées entre deux scans. Transmettre le résultat observable et les limites en français pour ci/README.md et story-docs. Aucune publication fonctionnelle avant GO.

### Exemples d’API
Aucun contrat HTTP créé ou modifié.
