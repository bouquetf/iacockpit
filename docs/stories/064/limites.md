# Sauvegarde locale — limites et reprise

Cette note complète la [procédure de reprise](../../guides/deploiement-local.md#reprendre-sur-un-poste-vierge) pour le socle de la [story 064](story.md). Les constats des [cycles 001](cycles/001/bilan.md) et [002](cycles/002/limites.md) restent datés et inchangés.

## Avant la capture

- **Confidentialité.** La base exportée, le catalogue, son historique Git, les fichiers temporaires et les copies interrompues restent en clair. Stockez-les sur un support chiffré de confiance, hors des volumes applicatifs, de Jenkins et de TEST. Réservez les droits au propriétaire et protégez aussi les transferts. Le système, les administrateurs du poste et les personnes contrôlant Docker restent de confiance. Le reçu et les sorties locales peuvent révéler des chemins.
- **Intégrité.** Gardez ensemble `verified.json` et le dossier de génération correspondant. Les empreintes détectent un écart avec la référence conservée. Si quelqu’un remplace aussi les références, leur concordance ne prouve ni l’origine ni l’authenticité de la copie. Ne restaurez que depuis une source de confiance. Le reçu de mise en service `receipt.json` décrit la tentative et ne remplace aucune pièce.
- **Installation.** La commande vise la configuration standard sur le port 8080. Une autre valeur de `IACOCKPIT_PORT` entraîne un refus. Conservez l’image installée et les versions compatibles. Le contrôle du nom `db` exige un seul réseau applicatif et une adresse IPv4 unique. Il vérifie la résolution depuis le conteneur juste avant la capture. Il ne consulte pas le cache DNS de la JVM et ne protège pas contre un changement de réseau ultérieur. Conservez une configuration stable pendant l’opération.
- **Catalogue.** Fermez les éditeurs et suspendez les synchronisations et opérations Git pendant la capture. Le montage en lecture seule côté application laisse l’hôte libre d’écrire. Les inventaires avant, pendant et après repèrent les différences observables. Un changement transitoire entre deux lectures peut leur échapper.

## Incident et reprise

1. Si la capture échoue, conservez la dernière génération vérifiée, identifiez la cause et contrôlez l’espace libre. Des dossiers incomplets peuvent subsister. Ne modifiez pas le pointeur pour promouvoir une copie. Une ancienne réussite ne valide pas la nouvelle mise à jour.
2. En cas d’interruption Docker, notez l’opération et, si disponibles, le nom exact et la valeur `attempt`. Une réponse perdue après création peut être réconciliée par inventaire. Une création achevée après le dernier contrôle peut laisser une ressource même sans message **Cleanup unconfirmed**. Si Docker est inaccessible, le nettoyage reste incertain.
3. Une fois Docker disponible et les opérations terminées, refaites l’inventaire. Suivez le guide de reprise pour rapprocher nom, identifiant, étiquettes, tentative, image, volume et montages. En cas de doute, conservez la ressource. Ne lancez aucune purge générale et préservez les cibles de restauration réussies.
4. Une restauration contrôlée recrée une cible isolée, sans port publié. La remise en service demande une décision distincte. Avant toute bascule, suspendez les écritures, traitez les écarts depuis la capture, vérifiez la compatibilité et le retour arrière, puis contrôlez les données et le parcours applicatif. La recette ne bascule aucun trafic.

## Mesures du 30 décembre 2026

Sur le plus grand historique essayé, l’écriture concurrente a attendu environ **3 secondes** et le conteneur source a atteint **187,1 Mio**. Prévoyez une période calme. Si le délai du client expire, contrôlez l’état enregistré avant de réessayer.

| Événements | Relation avec index (octets) | Dump (octets) | Source, départ → maximum (Mio) | RSS max. (Mio) | Relevés | Écriture (s) | Verrou encadré (s) | Capture (s) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 24576 | 16988 | 77,0 → 87,9 | 27,5 | 112 | 2,412 | 2,534 à 3,029 | 9,588 |
| 10000 | 1310720 | 44894 | 79,6 → 90,2 | 27,2 | 122 | 2,617 | 2,724 à 2,968 | 9,716 |
| 100000 | 12681216 | 298077 | 117,9 → 187,1 | 62,1 | 140 | 2,992 | 3,104 à 3,345 | 10,724 |

### Protocole reproductible

Pour reproduire les mesures historiques avec Python 3.13.7 sous Windows, Docker local 29.9.2, cgroup v2 et l’image locale PostgreSQL 17.12, utiliser la version du 30 décembre 2026 et exécuter `python -B tools/recovery_capture_probe.py`. Voir la [sonde](../../../tools/recovery_capture_probe.py) et les [mesures brutes](cycles/003/mesures.json).

- Un essai par taille en série. Source neuve et cible vierge hors réseau, chacune limitée à un processeur, 1 Gio et 128 processus. Deux projets, une action partagée, un historique de mutations très répétitif et le même catalogue synthétique de 10 240 octets au format tar. Aucun préchauffage dédié. Le calcul de référence avant capture peut déjà alimenter les caches.
- La sonde observe une mise à jour bloquée sur `actions`, son processus et le verrou `SHARE` qui la retient. La colonne « Écriture » va de `pg_locks.waitstart` à `UPDATE … RETURNING clock_timestamp()` du même processus. Elle inclut le traitement jusqu’au retour de la ligne. Les durées intérieure et extérieure du contexte de verrouillage, sur l’horloge monotone de l’hôte, encadrent la détention réelle. L’instrumentation ajoute du temps. La capture complète inclut la restauration de contrôle et le redémarrage, après libération du verrou.
- Sous verrou, avant l’écriture puis toutes les 20 ms environ plus le coût de lecture, la sonde relève `memory.current` du conteneur source (cache et commandes compris) et la plus grande mémoire résidente observée pour un processus postgres (pages partagées incluses). Ces colonnes ne s’additionnent pas. Elles excluent la cible et le client hôte. Un pic bref peut échapper aux relevés. La sonde limite le suivi à 6 000 relevés et l’instruction SQL à 120 s.
- Sur les trois tailles, la mutation est validée sur la source après déblocage. La génération vérifiée conserve l’état initial, avec contrôle du catalogue et de la base après redémarrage. Les ressources temporaires ont été retirées.

### Ce que ces essais ne garantissent pas

La comparaison SQL trie et agrège les lignes de chaque table. Sur de grandes tables ou des lignes plus longues, la mémoire, les fichiers temporaires et la durée de blocage peuvent augmenter. Prévoyez aussi la place pour les générations précédentes, les archives intermédiaires et la restauration. Le petit catalogue constant ne mesure pas l’effet d’un gros dépôt. Un passage, un seul écrivain et trois tailles ne donnent ni dispersion, ni capacité maximale, ni durée de reprise garantie. Aucun seuil de performance ne découle de cet échantillon.

Les migrations SQL sont celles du dépôt. Le registre Flyway et les références Git sont synthétiques. Le catalogue et la base résident dans le même conteneur source de test. La recette ne lance ni l’application complète ni un déploiement réel. Elle ne démontre ni la lecture d’un dépôt Git complet par l’application ni la récupération de futures sources persistantes.

### Vérification du profil Git

La recette actuelle `python -B tools/recovery_drill.py` et la sonde de capture utilisent Git sur le poste. Leur catalogue contient désormais un vrai commit synthétique. Sa taille peut différer des mesures historiques. Après redémarrage de la cible restaurée, la recette vérifie la révision du projet et relit `profile.yaml` depuis les seuls objets restaurés. Elle retire ensuite un objet sur une copie de test jetable et vérifie que Git refuse la lecture. Cette recette ne lance pas l’application et ne valide pas tous les profils d’un catalogue personnel.

### Contrat du manifeste

Au [cycle 003](cycles/003/bilan.md), la restauration simulée acceptait huit valeurs de type incorrect lorsque le test recalculait aussi la référence. Le [contrôle du format 1](cycles/004/task-008.md) refuse désormais ces huit cas et les champs obligatoires manquants avant toute création de volume ou de conteneur. Une date numérique ou un nombre de lignes booléen entraîne ainsi un refus même si l’empreinte correspond.

Les [tests de contrat](../../../tools/test_recovery_contracts.py) vérifient les copies Compose et celles issues d’un paquet promu. Un écart de contenu dans un instantané de structure valide peut nécessiter la comparaison avec la base restaurée. Les vérifications se répètent après redémarrage. Ne réécrivez jamais la référence pour faire accepter une copie.
