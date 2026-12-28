# Tâche #003 - Story #028 - Expurger les erreurs Docker du service TEST

## Objectif

Le succès reste possible. L’échec conserve la version saine et signale la tentative. Aucun marqueur dans les flux publics, rapports ni journaux.

## Contexte

- NFR: NFR-S-002 NFR-S-004 NFR-Q-009
- [Story 028](../story.md), C4 C5, [conception](../conception.md), [contrôles](../qualite.md), [protocole](../non-fonctionnel.md)
- [Fiche B01](../validation/2026-12-27-1333-7fba426/B01.md)
- Constats : B01
- Dépend de : Aucune
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_securite

Le service masque son exception mais le processus Docker hérite de stderr. Une substitution locale de la commande enfant dans check_output a écrit SYNTHETIC_028_STDERR sur la console avant son rejet (build/a028-isolation.log, 1/1). Aucun secret réel observé. La suppression des journaux HTTP ne protège pas ce flux.

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25, Python 3.13, code, tests, commentaires et messages de commit en anglais. Aucun commit ni publication. Cette fiche ne lance aucune reprise de la tâche 002. N’agir que sur mandat ultérieur et après vérification de la révision. Isoler stderr pour toutes les commandes du runtime, y compris la résolution du moteur. Préserver une erreur générique et corrélable sans reprendre les sorties brutes. Vérifier également les délais dépassés. Éviter de changer la sémantique du runner historique.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/deployment_runtime.py | Modifier | Protéger la frontière du processus Docker |
| ci/test_deployment_runtime.py | Modifier | Couvrir le témoin et le cas négatif |
| ci/runner/probe.py, ci/service.py | Lire | Vérifier le contrat existant |

### Signatures / Structures

docker(*args, **kwargs), local_host(), deploy_pending(registry, runtime=None). Points d’entrée dans ci/deployment_runtime.py:34–35, ci/runner/probe.py:33–34, ci/service.py:29–43.

### Tests à implémenter

Dans la fixture du runtime, remplacer uniquement le processus enfant par une commande locale qui écrit un marqueur fictif sur stderr, en succès puis en échec. Capturer les descripteurs du service et inspecter le journal et le rapport. Comparer avant et après sur données synthétiques sans accès au Jenkins existant. Vérifier que le test expose le défaut avant modification puis passe avec la protection. Ne jamais journaliser de paramètres personnels.

### Critère de fin - tests verts

1. Depuis la racine, `python -B -m unittest ci.test_deployment_runtime ci.test_deployment ci.test_broker`, `python -B tools/workflow.py --story 028`. Exécuter aussi `node --test ci/proxy.test.cjs` avec Node 22.20 ou compatible.
2. Uniquement sur pile jetable autorisée après contrôle des prérequis de ci/README.md (images locales, plages libres, configuration synthétique, Chromium verrouillé), `.\gradlew.bat quarkusBuild` et `python -B -m ci.probe_deployment`. Deux instances distinctes, refus sans perte, aucun résidu.
3. Codes zéro, aucun test supprimé ou ignoré, aucun nouveau diagnostic d’erreur. Le succès reste possible. L’échec conserve la version saine et signale la tentative. Aucun marqueur dans les flux publics, rapports ni journaux.
4. Remettre les preuves à qa_securite. Renommage en task-003-done.md réservé au coordinateur après validation indépendante.

### Documentation

Transmettre à story-docs le résultat observable et les limites de confidentialité ou de qualification pour le guide TEST en français. Aucune nouvelle API.
