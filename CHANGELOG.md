# Nouveautés

## À paraître

- [Story 080](docs/functional/080.md) — Après inscription de la story, laissez le lanceur actif pour reprendre le travail autorisé dès que son attente est levée. Une décision en cours suspend la reprise.
- [Story 073](docs/functional/073.md) — Avant une promotion, vérifiez les relevés de concurrence et de saturation du paquet. En cas de blocage, identifiez les mesures manquantes et préparez une nouvelle collecte avec une branche témoin.
- [Story 064](docs/functional/064.md) — Avant une mise à jour, sauvegardez vos projets, actions et profils, puis vérifiez leur récupération sur une instance isolée. La sauvegarde s’arrête si le nom `db` ne désigne pas clairement la base attendue. Un manifeste incomplet ou mal typé est refusé avant la création de la cible. Conservez la copie vérifiée dans un dossier privé hors de TEST.
- [Story 036](docs/functional/036.md) — Le service de préparation conserve la version et l’ordre des consignes lues pour chaque tentative. Gardez la révision d’origine disponible et approuvée pour la reprise. La consultation depuis une session d’agent reste à venir.
- [Story 040](docs/functional/040.md) — Définissez dans un brouillon les liens entre vos types et le nombre de cibles autorisées. Si un exemple enfreint une limite, l’API indique lequel corriger.
- [Story 063](docs/functional/063.md) — Dans Jenkins, ouvrez Build checks pour retrouver la révision testée, comprendre un échec et comparer les mesures au dernier build comparable.
- [Story 058](docs/functional/058.md) — Vérifiez votre environnement Java 25 et, avec des rapports approuvés, repérez les erreurs qui restent dans les fichiers préparés pour le commit. Le contrôle est manuel et nécessite une validation locale avant usage sur vos sources.
- [Story 071](docs/functional/071.md) — Vous pouvez retrouver les builds de branche et de master dans le même Jenkins local et consulter les anciens résultats sans les confondre avec une validation TEST.
- [Story 039](docs/functional/039.md) — Décrivez les types et propriétés de votre projet dans un brouillon par API, puis relisez-le sans modifier les données actives.
- [Story 070](docs/functional/070.md) — Retrouvez dans Jenkins le résultat de votre branche puis celui de master après fusion. Vérifiez la révision active avant d’ouvrir TEST.
- [Story 062](docs/functional/062.md) — Dans Story tracking, comparez le plan au travail réalisé et distinguez le verdict du cycle de la validation de la révision avant de décider de la suite.
- [Story 035](docs/functional/035.md) — Vous pouvez choisir les agents d’un projet, vérifier leurs rôles et confirmer tout changement de version du profil. Les projets existants conservent leurs réglages.
- [Story 034](docs/functional/034.md) — Ouvrez **Local chat** pour poser une question au modèle de votre poste, même sans projet sélectionné. Si le moteur est indisponible, votre brouillon reste dans le champ pour réessayer.
- [Story 033](docs/functional/033.md) — Vos actions existantes conservent leur état, leur planification et leurs liens. Une action partagée reste modifiable depuis les deux projets sans créer de copie.
- [Story 032](docs/functional/032.md) — Vous pouvez ouvrir et renommer un projet vide, puis le mettre en pause ou le reprendre sans perdre ses liens. Aucune ressaisie n’est nécessaire.
- [Story 028](docs/functional/028.md) — Vous pouvez ouvrir la version TEST vérifiée de chaque branche, comparer les révisions et retrouver les rapports après l'arrêt de Jenkins. Dans Docker Desktop, chaque nouvelle tentative regroupe ses trois services dans un projet Compose.
- [Story 027](docs/functional/027.md) — Avec `--promotion-only`, vous pouvez vérifier quel paquet a été testé avec la branche cible et pourquoi il est admissible ou bloqué, sans demander de déploiement sur TEST. Archiver des documents identiques hors du périmètre analysé ne bloque plus cette vérification. Si l’enregistrement d’un projet échoue, votre brouillon reste disponible et le focus revient sur Save Project, sauf si vous l’avez déplacé.
- [Story 066](docs/functional/066.md) — Vous pouvez voir quels contrôles relancer après une correction, quelles preuves restent valides et comment partager une seule exécution finale.
- [Story 057](docs/functional/057.md) — Vous pouvez voir quelles comparaisons ont été réutilisées, retrouver leurs rapports et reprendre une validation une seule fois à réception de la preuve attendue.
- [Story 031](docs/functional/031.md) — Si le contrôle d’accès est indisponible pendant la modification d’un projet, votre brouillon reste dans le formulaire. Vous pouvez réessayer après le rétablissement du service.
- [Story 026](docs/functional/026.md) — Vous pouvez vérifier un commit local dans Jenkins, retrouver le motif d’un blocage après nettoyage et identifier le paquet effectivement testé.
- [Story 056](docs/functional/056.md) — Vous pouvez distinguer les alertes introduites par une modification des alertes existantes. Les cycles déjà ouverts conservent leurs règles.
- [Story 030](docs/functional/030.md) — Vous pouvez construire le serveur et le client web en une commande avec Java 25 et choisir le port local du cockpit dans Docker Compose.
- [Story 025](docs/functional/025.md) — Vous pouvez suivre dans Jenkins les révisions Git locales autorisées, consulter le dernier état connu pendant une interruption et relancer explicitement la même révision.
- [Story 001](docs/functional/001.md) — Vous pouvez créer et modifier vos projets, suivre une même action dans plusieurs projets et reprendre un brouillon après un conflit. Vous pouvez aussi réessayer un enregistrement sans doublon et conserver la cible d’un lien en refusant son abandon. Si un projet apparaît sous son identifiant, renommez-le avant d’enregistrer vos modifications.
