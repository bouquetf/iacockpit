# Story 034 · Cycle 003 · GO avec réserves · RENDRE_AVEC_RESERVES

Première tentative sur deux de la nouvelle série, environ 21 min entre plan et résultat sur story/034 à 0745fbc. [Audit](../../validation/2026-12-27-1439-0745fbc/index.md), [suivi](suivi.md) et [story source](../../story.md). Les quatre liens de spécification et dépendance des copies figées sont relatifs au dossier source.

## Valeur et réalisation

Le dialogue français fonctionne hors ligne avec le modèle chargé. En cas de panne, le brouillon reste disponible et la lecture des projets fonctionne. Après accord visuel, la seule [tâche prévue 003](task-003.md) est terminée. Les quatre PNG approuvés remplacent les références. Aucun changement de fonctionnalité ou de tolérance. B01 reste corrigé et UI01 est résolu après revalidation. Aucune tâche ouverte.

## Vérification

Chromium passe de 41 à 45 succès sur 45 en 42,3 s. Dix contrôles axe sans violation. Clavier vérifié aux quatre largeurs, focus et brouillon conservés après 503 simulé. Diagnostics errors-v1 renouvelés 4/4. Réemploi contrôlé des 150 tests Java et 90 tests web. Aucun seuil manqué. Certaines passes spécialisées en contexte partagé, avec contre-revues séparées. Aucun dépassement de mandat produit.

La première collecte CPU a été reprise après une erreur de format de docker top. La seconde a enregistré quatre réponses correctes en 419 à 1 805 ms, dont une paire simultanée. Après arrêt, 503 en 16 ms et projets à 200. Aucun marqueur retrouvé dans les journaux. Pic cgroup de 33 514 242 048 octets, comprenant le préchauffage et les caches. Voir build/wave3/cpu-verified.log et witness.log.

## Réserve et décision

Le préchauffage direct a pris 111,6 s. Un démarrage à froid antérieur a dépassé 120 s et entraîné une erreur 503. Surveiller ce délai après redémarrage. Pas de nouvelle mesure à froid via la passerelle. GPU et mémoire individuelle non qualifiés. [Guide](../../../../functional/034.md) et [journal](../../../../../CHANGELOG.md) vérifiés. Choisir la préparation de livraison avec réserve, une étude distincte du démarrage à froid ou la pause. Coordonner la passerelle avec #032 et #033 avant livraison.
