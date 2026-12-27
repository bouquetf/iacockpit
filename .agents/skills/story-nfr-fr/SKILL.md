---
name: story-nfr-fr
description: Évaluer les risques non fonctionnels du projet avant développement puis mesurer les critères retenus pendant la validation.
---

# Stratégie non fonctionnelle

## Avant réalisation

Lire le [référentiel transversal](../../../docs/specification/exigences-non-fonctionnelles.md). Appliquer O selon le périmètre, suivre R sans bloquer et exclure N. Une nouvelle exigence attend un arbitrage utilisateur explicite. Un risque justifie une investigation, sans créer de seuil ni imposer une manipulation supplémentaire si une preuve suffisante existe. Inscrire au backlog les défauts antérieurs hors périmètre.

La spécification définit les résultats attendus. Reporter les identifiants NFR et liens sources dans non-fonctionnel.md avec les critères de la story, les tâches, la méthode et les preuves. Les identifiants locaux de sonde peuvent compléter ces références. Pour une ancienne story, rapprocher les exigences existantes par lien et texte sans imposer de migration. Signaler les lacunes à specification-fr ou specification-en. Les obligations du dépôt, décisions explicites et régressions avérées restent applicables indépendamment du format.

Confier à qa_nonfunctional l’étude de la story, du contexte d’usage, des données, de la pile, des dépendances et des incidents connus. Lire les exigences et preuves de référence existantes. Pour chaque famille décider requis, exploratoire ou non applicable avec justification. Consigner dans docs/stories/NNN/non-fonctionnel.md ou dans le dossier d’audit si la story est absente. Un audit ne modifie pas les décisions antérieures.

Pour chaque contrôle bloquant, citer le critère obligatoire ou la politique applicable. Choisir la preuve suffisante la moins coûteuse et préciser ce qu’elle ne démontre pas. Une famille requise ne rend pas tous ses exemples obligatoires. Réexaminer ce choix si le diff évolue, sans déclasser une exigence ni un échec observé.

- CI, outillage ou documentation sans effet utilisateur direct ou indirect — vérifier le mécanisme et les preuves exigées. Lancer Playwright et axe si prévus, sans ajouter une recette manuelle du produit.
- Impact visible même dans une story technique — cibler les états modifiés et leurs dépendances. Par exemple, pour une reprise après erreur, tester au clavier le focus, la présence de l’alerte et la visibilité des commandes.
- Pour chaque essai manuel (lecteur d’écran, zoom natif, etc.), préciser l’exigence explicite ou le risque essentiel restant sans autre preuve suffisante. À défaut, le classer exploratoire. Un test de rôle accessible ne prouve pas une annonce vocale. Une annonce explicitement requise et non vérifiée reste bloquante.

| Risque déclencheur | Preuve possible | Agent |
|---|---|---|
| Latence, volume, concurrence | distribution p50/p95 sur un jeu fixe, débit, mémoire, erreurs sous charge bornée | qa_performance |
| Disponibilité, reprise, stockage | interruption contrôlée et restauration sur copie jetable, intégrité, délais et pertes | qa_robustesse |
| Confidentialité, droits, dépendances | tests de refus et de non-divulgation, analyse défensive des dépendances et journaux | qa_securite |
| UI, compatibilité, accessibilité | parcours clavier, focus et zoom, états limites, axe, navigateurs supportés | qa_accessibilite et qa_navigation |
| Maintenabilité et portabilité | build depuis clone propre, duplication de règles, migrations, environnements supportés | qa_architecture et qa_statique |
| Observabilité | erreur simulée, diagnostic corrélable sans données sensibles | qa_nonfunctional |

Pour chaque risque retenu noter identifiant, critère associé, objectif et source, métrique et unité, charge, jeu de données, préchauffage, répétitions, environnement et ressources, seuil et règle de décision, outil/version, coût, étape, agent et rapport. Exemple de protocole pour une liste locale, comparer sur la même machine les p95 de trois séries après préchauffage avec le même jeu synthétique. Définir les tailles et le seuil avant les mesures. Ne pas inventer un SLO universel. Sans exigence, toute mesure de référence ou proposition de budget reste exploratoire jusqu’à décision en spécification. Si la cible indispensable reste indéterminée, signaler le besoin d’arbitrage. Toute nouvelle dépendance passe par qa_strategy et fix_outillage.

## Pendant et après

Au niveau tâche lancer une sonde courte si le risque est touché. En vague 4 faire mesurer les scénarios requis par les spécialistes, en série pour les mesures partageant les ressources. Borner durée, concurrence et espace, surveiller et interrompre en cas de saturation. Utiliser uniquement des données synthétiques et cibles isolées autorisées. Vérifier le nettoyage. Archiver méthode, valeurs observées, dispersion, écarts, version et limites. En vague 6 un seuil obligatoire dépassé ou non mesuré impose NO GO. Ne pas modifier le seuil après observation. Conserver les tendances exploratoires hors des corrections obligatoires.
