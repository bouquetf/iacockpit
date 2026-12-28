# Tâche #004 - Story #028 - Isoler la configuration Docker des conteneurs TEST

## Objectif

Aucune valeur du proxy fictif héritée par les trois rôles. Le refus des moteurs distants, les sondes locales et le retrait ciblé restent effectifs.

## Contexte

- NFR: NFR-S-002 NFR-S-006 NFR-C-010 NFR-Q-009
- [Story 028](../story.md), C2 C4, [conception](../conception.md), [contrôles](../qualite.md), [protocole](../non-fonctionnel.md)
- [Fiche B02](../validation/2026-12-27-1333-7fba426/B02.md)
- Constats : B02
- Dépend de : Aucune
- Priorité : P1
- Responsable : story_realisation
- Relecteur : qa_securite

Le client hérite de sa configuration malgré --host. Sur une configuration locale fictive et le helper réel, un conteneur proxy créé hors réseau a reçu HTTP_PROXY et http_proxy (build/a028/proxy-result.log, 1/1). État created, jamais lancé, retiré par ID. Même commande create pour app et db, non mesurés directement. Risque de transmettre des identifiants personnels, sans fuite réelle observée.

## Prompt

Appliquer AGENTS.md et CONTRIBUTING.md. JDK 25, Python 3.13, code, tests, commentaires et messages de commit en anglais. Aucun commit ni publication. Cette fiche ne lance aucune reprise de la tâche 002. N’agir que sur mandat ultérieur et après vérification de la révision. Utiliser une configuration CLI dédiée sans paramètres personnels, préserver l’adresse du moteur local vérifiée et les limites Docker. Contrôler app, db et proxy avec les seules valeurs synthétiques nécessaires. Ne lire ni exporter les réglages personnels.

### Fichiers concernés

| Fichier | Action | Description |
|---|---|---|
| ci/deployment_runtime.py | Modifier | Protéger la frontière du processus Docker |
| ci/test_deployment_runtime.py | Modifier | Couvrir le témoin et le cas négatif |
| ci/runner/probe.py, ci/service.py | Lire | Vérifier le contrat existant |

### Signatures / Structures

local_host(), docker(*args, **kwargs), Runtime.start(self, candidate, package). Points d’entrée dans ci/deployment_runtime.py:26–35 et 81–122, ci/runner/probe.py:33–34.

### Tests à implémenter

Utiliser un DOCKER_CONFIG temporaire contenant uniquement proxies.default.httpProxy avec une URL fictive .invalid. Créer sans démarrage et sans réseau un témoin avec image locale épinglée et --pull=never. Relever uniquement les noms hérités puis retirer son propre témoin. Comparer avant et après sur données synthétiques sans accès au Jenkins existant. Vérifier que le test expose le défaut avant modification puis passe avec la protection. Ne jamais journaliser de paramètres personnels.

### Critère de fin - tests verts

1. Depuis la racine, `python -B -m unittest ci.test_deployment_runtime ci.test_deployment ci.test_broker`, `python -B tools/workflow.py --story 028`. Exécuter aussi `node --test ci/proxy.test.cjs` avec Node 22.20 ou compatible.
2. Uniquement sur pile jetable autorisée après contrôle des prérequis de ci/README.md (images locales, plages libres, configuration synthétique, Chromium verrouillé), `.\gradlew.bat quarkusBuild` et `python -B -m ci.probe_deployment`. Deux instances distinctes, refus sans perte, aucun résidu.
3. Codes zéro, aucun test supprimé ou ignoré, aucun nouveau diagnostic d’erreur. Aucune valeur du proxy fictif héritée par les trois rôles. Le refus des moteurs distants, les sondes locales et le retrait ciblé restent effectifs.
4. Remettre les preuves à qa_securite. Renommage en task-004-done.md réservé au coordinateur après validation indépendante.

### Documentation

Transmettre à story-docs le résultat observable et les limites de confidentialité ou de qualification pour le guide TEST en français. Aucune nouvelle API.
