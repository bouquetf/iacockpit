# Décision locale du 22 décembre 2026

Appliquer progressivement [ADR 001](../../architecture/adr-001-modules-gradle.md). Pour C1, extraire Actor et ActorProvider sans changer leurs packages dans :foundation. Le fournisseur local et Quarkus restent à la racine. Le module unique ne protège pas la frontière et déplacer le serveur changerait inutilement les chemins. Reporter les domaines interdépendants à #031–033.

Pour C2 et C3, garder npm → ressources → paquet Quarkus et build/openapi. Un cycle ou une dérive du contrat bloque le build ou la recette. Aucun changement de données, routes ou écrans. Retour au paquet 8661456 sur le même schéma.
