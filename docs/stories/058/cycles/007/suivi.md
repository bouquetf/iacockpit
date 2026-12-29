# Cycle 007 · Comparaison des positions et contrôle intégré

Reprise autorisée après 006 sur story/058, base 8da62e5, politique errors-v1. Seuls les témoins synthétiques sont autorisés pour les moteurs, en conteneurs sans réseau et sans publication, avec consignation des demandes bloquées. Conserver les changements locaux. Le développement anticipé de 003 reste distinct de son activation sur projet réel. L’audit et le bilan suivent les missions déclarées.

## Contrôles avant la correction des renommages

- Plan simple, registre et git diff --check réussis. Vérification manuelle des exigences historiques. Aucun fichier indexé pour livraison.
- 183 tests des outils en 242,206 s avec code 0, dont les 23 tests du convertisseur. Les 16 tests du workflow passent en 0,919 s. Les contrôles ciblés sont inclus dans la suite globale. Les diagnostics ponctuels de l’IDE principal sur les six fichiers Python modifiés sont vides.
- [Comparaison et coûts](task-002.md) et [parcours de précommit](task-003.md) sur les seuls témoins autorisés. Zéro volume SDK ou conteneur des deux images restant après les mesures. Les fichiers bruts restent privés hors Git. Aucun essai réel sur le dépôt, aucune activation de hook ou publication.
- La relecture a entraîné le durcissement des contrôles de coordonnées et d’inventaires, puis la lecture unique des octets de chaque lanceur et du fichier release. Le mode --prepare et les contrôles du cache ont été rejoués après ces corrections.

## Contrôles finaux

L’audit a relevé un risque de perte de règle après renommage exact. Le coordinateur a suspendu la synthèse, confié la correction à adapter58, fait relire le delta et rejoué les contrôles. Le registre a été ajusté pour les durées des missions. Les [empreintes finales](candidate.json) identifient les scripts locaux sur la base 8da62e5.

- `python -B -m unittest discover -s tools` termine avec 184 succès en 236,710 s, dont 23 tests de conversion exécutés séparément en 0,386 s.
- `python -B -m unittest discover -s .agents/skills/story-loop-fr/scripts` termine avec 16 succès en 0,890 s, soit 200 tests distincts au total. Codes 0.
- `python -B tools/workflow.py --story 058`, même commande avec le registre 007 et `git diff --check` réussissent. Les quatre contrôles ponctuels IDE refaits après correction ne signalent aucun problème.
- Les [huit contrôles sur pièces réelles](index-verified.json) sont rejoués après la correction. Les décisions et niveaux concordent avec la série antérieure. Le guide indique les temps de cette dernière révision.
- La limite de création de contextes distincts a imposé la réutilisation de missions de lecture seule pour certaines passes de validation. Les auteurs ne valident pas leurs changements. Les durées individuelles de coordination ne sont pas établies.

## Clôture locale

Avis indépendant GO avec réserves. Les tâches 002 et 003 ont été renommées task-002-done.md et task-003-done.md après vérification des empreintes et de l’absence de destination. Les liens relatifs aux deux tâches dans les reçus et index antérieurs pointent désormais sur les fichiers terminés. Les verdicts et les textes des tâches sont conservés. Contrôle strict après clôture, ordre vide. Décision RENDRE_AVEC_RESERVES, sans tâche ouverte.

La procédure story-docs a créé le [guide fonctionnel](../../../../functional/058.md) et une unique entrée dans les [nouveautés](../../../../../CHANGELOG.md). Contrôle --check réussi. L’activation sur sources réelles reste conditionnée à une revue indépendante du circuit local et de la couverture des plugins. Aucune publication Git ou Jenkins.

## Préparation de la PR

Les [empreintes Git](git-blobs.json) portent sur les octets indexés. Les huit scripts correspondent au candidat testé après normalisation CRLF vers LF de inspect_index.py, inspection_adapter.py et leurs deux tests. Les empreintes de travail historiques sont conservées. Les plans de cycle utilisent le chemin relatif du worktree pour ne pas publier les chemins du poste.

### Reprise après Jenkins sur la PR #72

Le candidat bfa2192 a échoué à la découverte isolée des tests (177 cas dont une erreur de chargement). Les deux modules de test concernés rendent désormais la racine disponible uniquement pendant leurs imports, indépendamment de l’ordre de découverte. Les empreintes ci-dessous remplacent celles de ces deux tests pour la reprise.

- tools/test_inspection_adapter.py `3e3120e97064644151d633e2c1553b073461ce7cc3c5560d49a51ba7c006e1c6`
- tools/test_qodana_report.py `ea0f8b14e01dbc066062dbf4425389831acee6e134f095129da3c36808cf198b`
