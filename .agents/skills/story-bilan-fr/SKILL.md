---
name: story-bilan-fr
description: Produire ou reprendre le compte rendu d’un cycle de story à partir du plan, des reçus et de l’audit correspondant, sans réexécuter la réalisation.
---

# Bilan d’un cycle

`$story-bilan-fr story 001 cycle 002`. Utiliser le cycle indiqué ou le dernier dossier numérique si omis. Ne jamais substituer le dernier audit d’une autre vague.

Confier la synthèse à un nouveau sous-agent story_bilan en lecture seule. Fournir le dossier `docs/stories/<id>/cycles/<numéro>/`, plan.json, suivi.md, reçus des tâches, resultat.json, l’index de validation associé et le bilan précédent. Appliquer les règles d’isolation de [story-loop-fr](../story-loop-fr/SKILL.md). Sans résultat complet, indiquer « validation incomplète », la preuve manquante et la phase à reprendre. Ne pas inventer de verdict.

Le parent vérifie le rapprochement, publie `bilan.md` dans le cycle et communique les conclusions dans le chat. Si un bilan identique existe, le réutiliser. Conserver toute version antérieure et suffixer les compléments. Pour une validation incomplète, utiliser `bilan-partiel.md`. Ne toucher à aucune tâche ou preuve. En usage autonome, s’arrêter ici.

## Format de restitution

Indiquer le numéro de tentative sur deux, la durée, les reprises et les motifs de pause issus de resultat.json. Distinguer une répétition de cause, un budget épuisé et une dépendance externe. Préciser le changement de stratégie nécessaire à une reprise. Donner le bilan des seuils non fonctionnels et des écarts de mandat, sans exposer de données personnelles.

- **Story et cycle — verdict, décision.** Donner la raison principale en langage métier et la différence avec la validation précédente.
- **Valeur et conception.** Comparer le bénéfice attendu et obtenu. Expliquer les composants, flux, contrats et compromis qui ont changé.
- **Réalisé.** Tâches prévues, terminées, échecs et reports avec numéros. Expliquer concrètement les effets pour l’utilisateur. Distinguer une tâche terminée d’un constat résolu par revalidation.
- **Vérifié.** Candidat et périmètre, preuves fraîches ou réutilisées, durées mesurées ou inconnues, tests distincts par suite, échecs, contrôles non exécutés et limites. Relier les preuves ou exemples significatifs au constat. Mentionner les contextes partagés si l’isolation a été dégradée.
- **Reste à faire.** Anomalies disparues avec preuve, persistantes, nouvelles et non revérifiées. Tâches créées ou réutilisées, priorité, responsable, dépendances, risques et éventuelle question bloquante.
- **Documentation fonctionnelle.** Sur décision positive, reprendre du suivi les liens vers le guide et le changelog fonctionnel, ou le motif d’absence. Signaler toute vérification incomplète. Ne générer aucun document fonctionnel depuis cette synthèse en lecture seule.

- **Limites et améliorations.** Séparer les corrections obligatoires des améliorations différables. Préciser leurs effets, leur priorité et les incertitudes.
- **Suite.** Lier l’index, le bilan et la première tâche disponible. Donner la cible Git, l’objectif, le critère de sortie et la limite du mandat. Annoncer la suite déjà autorisée ou la fin du travail. En cas d’attente technique, nommer le responsable et la condition de reprise. Si une décision manque, regrouper les choix compatibles avec leurs effets et attendre uniquement sur les opérations concernées. Aucun verdict ne vaut accord.
