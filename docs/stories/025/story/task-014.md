# Tâche #014 - Story #025 : Caractériser les résultats textuels inconnus de Jenkins

## Objectif
Vérifier si un résultat inattendu peut figer à tort l’historique d’une tentative. Préserver les extensions légitimes et la reprise sans nouvelle admission.

## Contexte
- [Story #025](../story.md), C3, base 8661456 et incrément local.
- [Fiche M03](../validation/20261223-0008-8661456/M03.md), risque à confirmer sur transport simulé. La tâche #012 couvrait les structures JSON de B06.
- Constats : M03
- Priorité : P2 facultative
- Responsable : story_realisation
- Relecteur : qa_robustesse
- Dépend de : Aucune
- Relire la [conception](../cycles/006/conception.md), la [qualité](../cycles/006/qualite.md), [CI-1](../cycles/006/non-fonctionnel.md) et la [spécification CI](../../../specification/ci-cd-locale.md).

## Prompt
Appliquer AGENTS.md et CONTRIBUTING.md. Rédiger en anglais le code, les commentaires, les tests, les exemples de code et les messages de commit. Préserver les travaux locaux et les historiques. Aucun commit ni renommage par l’auteur.

Commencer par caractériser la persistance sur registre jetable. Identifier la version effective du contrôleur et ses extensions à partir de ci/jenkins/Dockerfile, ci/jenkins/plugins.txt et de la pile isolée. Citer la source versionnée du contrat de sérialisation de result et vérifier son extensibilité. La sonde M03 sur lookup seul et les valeurs observées sur la pile ne suffisent pas à établir une liste fermée.

Si le texte libre est valide, restituer la preuve sans changement produit. Si le contrat reste indécidable, expliciter la limite et laisser le constat ouvert. Uniquement si la valeur est démontrée invalide, la refuser à la frontière du client par une ValueError maîtrisée sans divulguer le corps de réponse. Conserver la reprise existante et le contrat v1. Aucun changement de schéma, de pipeline ou du cockpit.

### Fichiers concernés
| Fichier | Action | Description |
|---|---|---|
| ci/test_ci.py | Compléter | Caractérisation dans MonitorTest puis régression selon le contrat établi |
| ci/client.py | Modifier si confirmé | Contrôler le résultat terminal dans build_result |
| ci/registry.py | Lire | Vérifier la persistance et la sélection des tentatives en attente |

### Signatures / Structures
Conserver `parameters(row)`, `build_result(build)`, `Jenkins.request(self, path, fields=None)` et `Jenkins.lookup(self, rows)`. Le générateur produit (row, status, url, result) pour `Registry.record(self, row, status, url, result=None)`. Observer `Registry.reconcile(self)` et `Registry.history(self)` sur le même registre.

### Tests à implémenter
1. Admettre une pointe main par un seul POST simulé. Reprendre les actions du test test_invalid_matching_build_or_queue_fields_are_rejected avec les six paramètres de la ligne. Pour chaque rapprochement, préparer une file vide et un build numéro 1 correspondant, building faux, avec successivement SYNTHETIC_WITNESS et SUCCESS.
2. Avant correction, relever l’historique après chaque appel, y compris après réouverture du registre. Vérifier si finished conserve le témoin et le lien /job/main/1/ sans second GET du job. Si ce résultat est légitime, conserver cet oracle et justifier le caractère définitif de la première observation.
3. Si le risque est confirmé, exiger ValueError au premier rapprochement, historique intact, puis finished avec SUCCESS et le bon lien au second. Vérifier une seule ligne, le même identifiant et un seul POST sur toute la séquence. Un autre ATTEMPT ne doit jamais être retenu.
4. Couvrir les résultats légitimes établis, y compris SUCCESS et ABORTED, le maintien en running pour building vrai ou résultat nul, et le rejet des types invalides et de la chaîne vide sans écriture.

### Critère de fin - tests verts
Depuis la racine du worktree avec Python 3.13, Git, Docker Linux et Compose, utiliser uniquement les projets jetables de la suite et nettoyer leurs seules ressources.

1. `python -m unittest ci.test_ci.MonitorTest -v`
2. `python -m unittest discover -s ci -v`
3. En cas de changement, exécuter `python -m compileall -q ci`, `docker compose -f ci/compose.yaml config -q` et `python -B -m ci measure`. Appliquer CI-1 après échauffement sur trois paires, détection sous 60 s hors arrêt, au plus une exécution par branche et deux au total, budget cumulé de 1 800 s vérifié en accéléré après reprise. Aucune perte, duplication, exécution interdite ou fuite.
4. En cas de changement, inspecter ci/ au complet sur copie indexée identique avec PyCharm 2026.3.2, SDK 3.13 et profil Project Default de HEAD inchangé. Zéro erreur ou avertissement, même faible, sans masquage.

Exiger les codes 0 sur l’état final, sans saut, suppression, désactivation ni régression. Archiver sous build/validation/ les preuves expurgées et datées, versions, empreintes, compteurs, mesures et limites. Seul le parent peut renommer en task-014-done.md après conclusion étayée, contrôles verts et relecture indépendante.

### Documentation
Consigner la source du contrat, le comportement visible dans status et la distinction entre simulation et observation réelle. Transmettre en français le résultat et ses limites pour ci/README.md et story-docs à la livraison validée. Préserver les audits.

Contrat interne uniquement. Aucun exemple HTTP nécessaire.
