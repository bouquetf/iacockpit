# Cycle 005 · Intégration du SDK

Reprise autorisée le 29 décembre 2026 après le cycle 004. Branche story/058, base 0275a2f, politique errors-v1. Le responsable demande l’intégration des SDK IntelliJ ou Scoop. Aucune réinstallation nécessaire. Les essais IDE se limitent aux témoins synthétiques sans réseau, sans publication. Les modifications antérieures sont conservées.

La mission sdk58 porte sur le contrôle des SDK de la tâche 002. Relecture indépendante sdkr58 puis reprise ciblée du risque de changement de jonction. Le parent vérifie les installations réelles et les sondes jetables. L’activation de 003 reste conditionnée à la qualification des moteurs.

Les suites finales réussissent avec 160 tests des outils en 183,110 s et 16 de la boucle en 0,873 s. Les 10 tests ciblés sont inclus. Rapports privés sous build/cycle005. Le plan de missions et git diff --check passent. L’IDE connecté au projet principal ne remonte aucun diagnostic ponctuel sur les deux scripts Python modifiés. Le second passage de la sonde Java isolée réussit sur les deux témoins. Voir le [reçu](task-002.md). Les contrôles de 003 restent ceux du cycle 004.

Le bloc du [guide technique](../../../../guides/workflow.md#contrôler-le-sdk-linux-sur-les-témoins-java) a été rejoué directement depuis le Markdown sur deux nouveaux conteneurs sans réseau. Les deux premiers passages échouent sur le même message précis. Les deux seconds passages terminent avec le code 0. Les quatre SHA-256 XML sont identiques à ceux de java.json, avec les sept mêmes alertes. Les mêmes deux domaines ont été bloqués. Aucun hook installé, aucune publication ni modification des SDK du poste.
