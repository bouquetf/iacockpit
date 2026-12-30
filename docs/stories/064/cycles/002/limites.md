# Limites et pistes pour une éventuelle story future

Ce document ne crée ni story ni obligation de livraison. Les contrôles de sauvegarde restent limités au socle actuel.

## Conditions d’utilisation

- Utiliser la configuration locale standard sur le port 8080. La console de sauvegarde refuse une variable IACOCKPIT_PORT différente. Une prise en charge d’autres ports demanderait une vérification d’identité de la cible.
- Une réponse perdue après création est couverte. Si le démon finit une création après le dernier inventaire ou reste indisponible, contrôler manuellement les identifiants avant tout nettoyage. Une vérification différée pourrait compléter la procédure.
- Une future recette pourrait vérifier plus précisément tous les champs du manifeste et du reçu nominal. Aucune extension mise en œuvre dans ce cycle.

- Garder le catalogue hôte stable pendant la capture. Le montage en lecture seule protège des écritures de l’application. Les comparaisons successives détectent les divergences observées, sans verrou global sur l’hôte.
- Les copies sont privées et en clair. Les empreintes détectent les altérations accidentelles. Elles ne prouvent pas la provenance. Les administrateurs du poste et du démon Docker restent de confiance.
- Une restauration recrée une cible isolée. La remise en service et la suspension des écritures pendant une bascule complète restent distinctes de cet essai.
- La liste des configurations admises est volontairement stricte. Une propriété nouvelle, même bénigne, peut exiger une revue avant mise à jour.

## Pistes facultatives non réalisées

| Question | Bénéfice attendu | Preuve à envisager |
|---|---|---|
| Combien de temps les écritures attendent-elles sur un historique volumineux ? | Évaluer la durée du verrou et la mémoire des agrégations SQL | Mesures sur jeux synthétiques croissants, sans seuil arbitraire |
| Quelle place occupent les générations interrompues ? | Définir une règle de conservation sans perdre la dernière copie vérifiée | Inventaire privé avant et après interruption, sans purge automatique |
| Comment limiter les informations du reçu de mise en service ? | Éviter le chemin absolu déjà affiché avant cette story | Vérifier les sorties avec un marqueur fictif, en réussite et en échec |
| Peut-on vérifier la lecture de bout en bout par l’application ? | Compléter la comparaison des fichiers et des lignes | Utiliser un vrai catalogue Git synthétique, Flyway et un paquet applicatif de confiance sur cible vierge |

La recette actuelle emploie les migrations SQL du dépôt, un registre Flyway synthétique et des références Git fictives. Elle ne mesure pas un temps de reprise garanti.
