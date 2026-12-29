# Contrôles de la story 058

Les quatre critères de la [story](story.md) sont obligatoires. Base du cycle 007 au 29 décembre 2026, `8da62e5`. Conserver la politique du plan courant. Inspecter le code final sous JDK 25 avec le profil Project Default. Exiger les tests Python et l’absence de régression de la comparaison #056.

| Critère | Vérification | Preuve |
| --- | --- | --- |
| C1 | Reprendre deux espaces distincts, retirer puis rétablir le SDK | Réglages privés et changements locaux préservés |
| C2 | Comparer cas positifs et négatifs par langage avec IntelliJ | Matrice des règles, alertes faibles comprises, licence et écarts |
| C3 | Indexer partiellement, corriger sur disque puis changer l’index pendant analyse | Défaut indexé détecté, résultat périmé refusé |
| C4 | Rejouer à l’identique puis sans contrôle obligatoire | Réutilisation mesurée et attente explicite, CI indépendante |

Pas de changement produit Java, HTTP, UI ou migration prévu. Réexaminer ces familles si le périmètre évolue.
