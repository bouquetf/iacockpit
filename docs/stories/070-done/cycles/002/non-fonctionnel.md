# Stratégie non fonctionnelle

[Référentiel CI/CD](../../../../specification/exigences-non-fonctionnelles.md#infrastructure-cicd) et [parcours de confiance](../../../../specification/ci-cd-locale.md). Les six critères sont obligatoires. Les observations sont à fournir au cycle.

| Exigences obligatoires | Critères et tâches | Méthode et preuve |
|---|---|---|
| NFR-C-002 NFR-C-003 | C1–C3, 002 et 004 | Deux branches, une nouvelle demande sur A et master. Intervalles Jenkins, maximum une exécution par branche et deux au total. |
| NFR-C-006 NFR-C-007 | C2–C6, 001 à 004 | Rapprocher origine, dépôt, ref, SHA, parents, cible, tentative, version, job, build, rapports et tar. Refus avant allocation et aucune promotion de preuve absente, périmée ou remplacée. |
| NFR-C-008 | C4–C5, 002 à 004 | Conserver motif et rapports hors ligne après nettoyage. Zéro secret témoin. |
| NFR-C-010 NFR-C-011 | C1–C6, 001 à 004 | Inventorier réseaux, volumes, processus et données avant/après. Aucun accès croisé ni ressource jetable résiduelle. |

Recommandations C1, C4, C5 et C9 du référentiel. Mesurer détection hors arrêt sous 60 s, durée cumulée visée de 30 min, 4 CPU, 8 Gio de RAM et 10 Gio temporaires par runner. Examiner les sorties à 80 et 120 colonnes. Aucun dépassement indicatif ne supprime un contrôle obligatoire. C12 et C13 exclus par le référentiel.

Conserver les contrôles fonctionnels, sécurité, robustesse et accessibilité déjà exigés pour le paquet. Les étapes Jenkins doivent être lisibles en texte. Pas de nouvelle interface produit, d’API métier, de migration PostgreSQL ou de tableau de bord #063. Les données SQLite et les transitions de TEST exigent des essais de reprise. Aucun contrôle sur des données personnelles.
