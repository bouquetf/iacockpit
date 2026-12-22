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
- **Réalisé.** Tâches prévues, terminées, échecs et reports avec numéros. Expliquer concrètement les effets pour l’utilisateur. Distinguer une tâche terminée d’un constat résolu par revalidation.
- **Vérifié.** Tests distincts par suite, échecs, contrôles non exécutés et limites. Relier les preuves ou exemples significatifs au constat. Mentionner les contextes partagés si l’isolation a été dégradée.
- **Reste à faire.** Anomalies disparues avec preuve, persistantes, nouvelles et non revérifiées. Tâches créées ou réutilisées, priorité, responsable, dépendances, risques et éventuelle question bloquante.
- **Documentation fonctionnelle.** Sur décision positive, reprendre du suivi les liens vers le guide et le changelog fonctionnel, ou le motif d’absence. Signaler toute vérification incomplète. Ne générer aucun document fonctionnel depuis cette synthèse en lecture seule.

- **Suite.** Liens vers l’index, le bilan et la première tâche disponible. Annoncer la poursuite effective sur NO GO actionnable, ou indiquer pourquoi l’utilisateur reprend la main. En pause, donner la commande de reprise exacte et la cible Git.
