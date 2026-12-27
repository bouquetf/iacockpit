# Protocole #027

Reprendre les [budgets de #026](../../../026-done/non-fonctionnel.md) et la [spécification CI](../../../../specification/ci-cd-locale.md). Sonde par tâche puis vague 4 en série sur deux copies froides synthétiques, Python 3.13, JDK 25 et Gradle 9.9.4. Jenkins jetable distinct, 4 CPU, 8 Gio et 10 Gio temporaires par runner. Arrêter à saturation. Archiver dans la validation les versions, résultats individuels, dispersion et nettoyage. Tout contrôle requis manquant ou hors seuil impose NO GO.

- N1, C1–C5, qa_securite et qa_robustesse. Une substitution par champ, interruption et rejeu. Aucun faux succès, secret témoin, accès croisé ou résidu. Toutes les tentatives lisibles après nettoyage à 80 et 120 colonnes.
- N2, C6–C7, qa_statique et qa_architecture. Injecter séparément cycle, dépendance interdite, accès direct et alerte faible à la combinaison. Quatre refus, aucune alerte nouvelle ou aggravée admise. Contrôle positif de déplacement seul.
- N3, C3, qa_accessibilite. Playwright 1.66.1, axe 4.14.1 et clavier sur le paquet isolé, tous les parcours existants réussis, aucune violation nouvelle. Pas de nouvelle page de consultation, le CLI reste textuel.
- N4, C1–C2, qa_performance. Trois demandes sur deux branches et reprise. Détection sous 60 s hors arrêt, au plus une exécution par branche et deux en tout, maximum 30 min cumulées par tentative. Temps de collecte exploratoire en ms.
