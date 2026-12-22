# Story #014 : Indexer un partage NAS autorisé

**Lot :** 8

## Description

En tant qu’utilisateur, je veux rendre consultable un partage NAS autorisé afin de retrouver ses documents sans copier ni modifier les originaux.

## Critères d'acceptation

- [ ] Je sélectionne les racines NAS et le périmètre documentaire autorisé ; le connecteur n’accède qu’aux montages nécessaires et en lecture seule pour l’indexation.
- [ ] Un inventaire initial puis des scans incrémentaux mettent à jour un catalogue versionné avec identité de source, révision, lien ouvrable et droits.
- [ ] Une déconnexion conserve le dernier inventaire connu et indique que sa fraîcheur ou la permission courante n’est pas vérifiée ; une analyse incomplète ne provoque jamais une suppression massive.
- [ ] Seul un parcours achevé ou un événement fiable établit une suppression ; les droits sont revalidés avant restitution des titres, extraits et citations.
- [ ] Les recherches et lectures sont arbitrées par la passerelle ; l’indexeur ne peut pas accéder directement aux ressources métier ou contourner la passerelle en cas de panne.
- [ ] Le parcours hors ligne peut utiliser les contenus NAS uniquement selon une politique de copie locale et de validité des droits explicitement activée.
- [ ] Arbitrer les lectures du même fichier via chemin monté et MCP avec une identité commune, y compris pendant une écriture autorisée.

## Tests automatisés

- Test unitaire : calcul de révision et distinction entre inventaire incomplet et suppression.
- Test d’intégration : scan incrémental, indisponibilité réseau, droits et retrait d’une source.
- Test E2E : indexer un document, couper le NAS pendant un inventaire et vérifier qu’aucune suppression générale ni restitution non autorisée n’a lieu.
- Test de régression : GW-01, obtenir une version complète ou attendre lors de lectures concurrentes, puis rejouer la recherche vocale sur le LAN sans Internet.

## Documentation

- Documenter les racines et permissions autorisées, prérequis Docker Desktop et comportement hors ligne.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), version 8, SRC-01, SRC-02, LOCAL-01 et LOCAL-02.

## Valeur utilisateur

Le contenu du NAS devient retrouvable sans exposer les originaux ni confondre indisponibilité temporaire et suppression.

## Dépendances

- [Story #005](../005/story.md) — Indexer des sources locales et retrouver leurs preuves.
- [Story #021](../021/story.md) — Gérer les secrets d’intégration dans un portefeuille local.
- [Story #016](../016/story.md) — Découvrir un outil autorisé par son usage.
- [Story #004](../004/story.md) — Continuer une revue entre la voix et l’écran.
