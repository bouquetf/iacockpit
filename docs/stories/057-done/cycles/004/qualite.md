# Contrôles de la story 057

Les quatre critères de la [story](../../story.md) sont obligatoires. Base locale 9664d2d. Conserver la politique du plan courant. Inspecter le code final sous JDK 25 avec le profil Project Default. Exiger les tests Python et l’absence de régression de la comparaison #056.

| Critère | Vérification | Preuve |
| --- | --- | --- |
| C1 | Comparer les mêmes phases avant et après, signaler les compteurs indisponibles | Mesures brutes et écarts |
| C2 | Modifier dépendance et profil sans changer le commit, tronquer le rapport | Recalcul des seules preuves invalidées |
| C3 | Rejouer après correction et comparer au build de confiance | Verdict identique, promotion locale refusée |
| C4 | Simuler deux attentes puis la réception de la preuve | Zéro relance inutile, une reprise, JSON sans données sensibles |

Pas de changement produit Java, HTTP, UI ou migration prévu. Réexaminer ces familles si le périmètre évolue.
