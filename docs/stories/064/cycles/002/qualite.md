# Matrice de qualification 064

Cible Python 3.13.7 sur Windows, Docker local 29.9.2, PostgreSQL 17 disponible. Base a9f96ce. Un incrément vertical évite de brancher une sauvegarde sans restauration. Plan privé sous build/iac064. Les obligations suivantes conditionnent la clôture.

| Critère de [la story](../../story.md) | Succès | Refus ou limite | Preuve |
|---|---|---|---|
| 1 | Dump et catalogue du même état | Mutation pendant capture | Manifeste, test concurrent réel |
| 2 | Répertoire privé sans montage TEST | Lecture et suppression depuis TEST impossibles | Permissions et nettoyage isolé |
| 3 | Comparaison avant et après redémarrage | Rejet cible existante ou écart | Recette sur base neuve |
| 4 | Nouvelle copie vérifiée par restauration | Interruption, pièce absente ou corrompue, schéma inconnu | Tests unitaires et reprise de A après échec B |
| 5 | Inventaire installé et candidat couvert | Stockage inconnu | Tests du refus avant bascule |

Unit, lint et links par unittest ciblé, compilation Python et workflow --story 064. Inspection par relecture indépendante et diagnostics errors-v1. Integration et runtime par recette iac064 sans réseau et vérification des ressources. Workflow par tests de la barrière de mise à jour. Documentation et publication par revue de la procédure et traçabilité locale, sans publication externe. Suite finale applicable par python -B -m unittest discover -s tools sur candidat figé et réservé. Aucune modification du binaire Java, du navigateur, de l’API, de la CI ni des migrations, donc pas de build Quarkus, de packaging ou de parcours UI à qualifier ici. Inspection IDE recommandée. Sans Docker, poursuivre les contrôles de fichiers et contrats, refuser le GO.
