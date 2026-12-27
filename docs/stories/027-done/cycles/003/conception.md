# Conception de #027 du 24 décembre 2026

Proposition dans le cadre de l’ADR Jenkins local. Garder la chaîne de confiance de #026. Le seul contrôle de la source ne détecte pas les incompatibilités à la combinaison. Écarter toute fusion dans le dépôt utilisateur et toute décision déléguée au code soumis.

1. C1, C4, C5. Versionner le manifeste et lier chaque rapport à son contexte de production, dès le premier échec. Conserver la lecture v1/v2. Un succès de construction historique ne vaut jamais permission de promotion. Afficher des motifs contrôlés, sans sortie brute. Distinguer FAIL, BLOCKED et exemption motivée décidée côté confiance.
2. C2. Configurer la cible côté confiance. Figer les deux références à l’admission et adapter la clé SQLite sans perdre les anciennes tentatives. Conserver parent pour les rejeux. Tester la source puis la combinaison dans le même build. Utiliser un dépôt nu jetable indépendant, sans configuration candidate ni écriture dans la source. Réutiliser la source en avance rapide et tracer les deux entrées. En divergence, tracer les parents cible et source du commit synthétique. Conflit bloquant. Sans cible, contrôler la source seule.
3. C3, C6, C7. Exécuter sur le paquet isolé et rattacher les mesures à son empreinte. Comparer les diagnostics au parent cible selon #056. Refuser les rapports non comparables. Garder les contrôles de modules et de passerelle. Seul un producteur de confiance peut certifier une équivalence.
4. C1 à C7. Revalider références, paquet, preuves et résultat Jenkins terminal avant toute décision. CLI locale seule, sans déploiement. Revenir au mode métadonnées après drainage en cas d’incident, préserver archives et registre, interdire la promotion puis rejouer.

Références : [spécification](../../../../specification/ci-cd-locale.md), [politique](../../../../functional/056.md), [matrice](qualite.md).

### Complément C2 proposé pour ADR 002
Conserver le triplet dépôt, ref et SHA sans cible. Avec cible, ajouter sa ref et son SHA. Index unique pour les admissions initiales, y compris concurrentes. Une cible déplacée impose une nouvelle admission. Un rejeu conserve les entrées historiques et ne vaut jamais preuve pour les nouvelles références. Tester ces trois cas.
