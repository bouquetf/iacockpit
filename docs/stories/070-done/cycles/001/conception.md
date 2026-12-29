# Deux pipelines de confiance

Décision de conception du 28 décembre 2026 pour les six critères de la [story](../../story.md). Base 9a7b13e. La [spécification CI](../../../../specification/ci-cd-locale.md) conserve les barrières de #027 et la promotion TEST de #028. Cette évolution du routage ne change ni l’API métier ni PostgreSQL.

## Observation et admission (C1 à C3)

La configuration hôte de confiance fixe le dépôt, une origine explicite, les références autorisées et la cible des branches. Pour IA Cockpit la cible des PR est master. Le polling synchronise les seules pointes autorisées dans le clone isolé, sans exécuter de contenu du candidat ni lire ses paramètres Git comme autorité. Vérifier origine, formats, existence des objets et égalité avec les annonces avant publication atomique des références. Une erreur de synchronisation suspend les nouvelles admissions. Le mode dépôt local reste utilisable pour les fixtures et les archives. La cible de master est vide, même si master est aussi observé comme cible. Aucun alias de substitution des branches.

Le registre conserve la vraie référence et choisit le job selon son rôle. Deux branches indépendantes peuvent progresser ensemble. Une seconde tentative de la même branche attend hors exécuteur. Conserver la filiation des relances, retrouver une soumission incertaine par identifiant et réconcilier après redémarrage. La clé automatique distingue dépôt, branche, source, cible et routage afin qu’une ancienne tentative ne masque pas un nouveau parcours. Ne pas rejouer en aveugle un POST sans réponse. Au changement d’une pointe, le verdict antérieur reste historique.

## Exécution et preuves (C4 à C6)

Créer uniquement iacockpit-branches et iacockpit-master, désactiver les anciens jobs sans supprimer leurs archives. Une seule définition de confiance, des règles de référence distinctes contrôlées avant node et deux agents à un exécuteur. Écarter un job par branche et la sérialisation de toutes les branches dans un job commun. Étapes Jenkins visibles avec motif d’arrêt expurgé, phases source et combinée identifiables. Une sonde de métadonnées reste explicitement insuffisante. Les rapports détaillés et comparaisons entre branches relèvent de #063.

Conserver le protocole de preuve 027 si ses champs existants suffisent. Le job et la référence figurent dans l’identité vérifiée de bout en bout. Séparer lecture des anciennes preuves et droit de promouvoir. Contrôler les pointes lors de la décision. Le build master porte sur la révision effectivement intégrée et produit sa propre archive vérifiée. Aucune copie de verdict depuis la branche. TEST isolé reste conditionné à la promotion complète. La dernière TEST saine est conservée. Aucun accès à l’installation personnelle.

## Retour arrière

Sur instance jetable, arrêter l’admission, vider ou réconcilier la file, préserver base, archives et configuration ensemble avant migration. En cas d’échec, revenir à la version et à la sauvegarde correspondantes hors ligne, sans perte de filiation ni réécriture des preuves. La migration de l’instance permanente reste du ressort de #071. Les contrôles sont précisés dans [qualité](qualite.md) et [exigences](non-fonctionnel.md).

## Arbitrage après revue de faisabilité

Les deux écarts C2 et C3 relevés par reviewdesign70 sont retenus. Le contrôleur doit disposer avant toute allocation d’une preuve émise par l’hôte après observation, indépendante des paramètres non fiables. Publier atomiquement dans un répertoire dédié, accessible uniquement à l’hôte et en lecture seule au contrôleur, une autorisation par tentative liant origine approuvée, dépôt, job, source et cible, identifiant et parent. Le code de confiance du contrôleur vérifie la correspondance, la fraîcheur et l’unicité d’attribution au build, refuse par défaut et recontrôle après attente. Ne pas exposer de secrets ni de répertoire complet de configuration. L’adaptation technique est permise si les mêmes propriétés sont démontrées en déclenchement direct et en reprise.

Jenkins reste seul ordonnanceur. Réserver la branche avant node, sans bloquer les autres branches. Vérifier les dépendances épinglées des étapes et du mécanisme de réservation sur le cluster jetable. Les tâches distinguent synchronisation hôte, admission et ordonnanceur, preuves puis qualification. Préserver la lecture des fixtures historiques sans voie de contournement dans le parcours actif.
