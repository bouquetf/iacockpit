# Tâche 002 ouverte — cycle 001

story/070, 9a7b13e6b45c4e80c31c3ef6788a1855d1164934, 28 décembre 2026 de 15 h 43 à 16 h 10, environ 27 minutes. Auteurs story_realisation a702 puis a702b (16 h 02–16 h 04), story_relecture r702 puis r702b, qa_increment i702 puis i702b. Contextes distincts, modèles et coûts non exposés. Pas de substitution.

Le scan synchronise les références et choisit iacockpit-master ou iacockpit-branches. L’hôte autorise la demande et le contrôleur vérifie son identité avant allocation. Les étapes sont nommées. Avant reprise, un rejeu rejeté de plus petit numéro pouvait prendre la place du build détenteur. Désormais seul un détenteur marqué après acquisition atomique peut conclure la tentative. Sans marqueur après sortie de file, le diagnostic peut rester indéterminé.

Fichiers sous ci/ — broker.py, client.py, compose.yaml, example.json, jenkins/{Jenkinsfile,init.groovy,jobs.json,plugins.txt}, measure.py, qualification_metrics.py, registry.py, service.py, source.py, test_broker.py, test_build.py, test_ci.py, test_cluster.py. Voir build/070/002/{rapport.md,sha256.txt} et build/070/002b/{receipt.txt,after.txt} pour la reprise des quatre fichiers.

- python -B -m unittest ci.test_sync ci.test_ci ci.test_cluster — première empreinte 53/53 en 285,280 s, code 0. Après reprise 53/54 en 292,608 s, code 1, build/070/002b/full.log. Piles jetables et réseau privé décrits au suivi. La suite ciblée a démarré pendant la relecture. Aucune qualification de livraison.
- python -B -m unittest ci.test_broker ci.test_deployment ci.test_deployment_runtime ci.test_build.BatchTests ci.test_build.ModuleReportTests — 115/115 en 83,034 s, code 0 sur première empreinte uniquement, consumer-final.log.
- Reproduction code 1 dans 002b/repro.log. python -B -m unittest ci.test_ci.MonitorTest — 36 réussites après correction, code 0. i702b confirme 47 réussites avec python -B -m unittest -v ci.test_ci.MonitorTest ci.test_sync. python -B tools/workflow.py --story 070 et git diff --check réussis, couverture NFR manuelle.

NFR-C-002 et 003 — deux exécutions au plus, une par branche. Chevauchement de 4 053 ms entre branches et séparation de 245 ms pour la relance sur première empreinte. Après reprise, trois arrêts concordants mais 14 684 ms calculées pour une relance attendue entre 15 000 et 25 000 ms exclus à droite. r702b refuse la clôture. Mesurer la sortie réelle avec la même horloge que la réservation avant de conclure sur le délai. Conserver les seuils.
NFR-C-006 et 007 — refus avant allocation, identités et rejeu vérifiés sur cluster et par le moniteur. Décision de promotion et substitution du paquet à contrôler en 003–004.
NFR-C-008 — expurgation des consoles contrôlée dans expired_interval, archivage complet à qualifier.
NFR-C-010 et 011 — séparation et absence de résidus attendues. Contrôle initial des 22 projets dans resources.txt, puis zéro correspondance parmi conteneurs actifs, réseaux, images et volumes pour les huit identifiants de full.log. Pas de déploiement personnel.

Prompt inchangé. Pas de seconde reprise dans cette tâche.
