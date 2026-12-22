# Story #016 : Découvrir un outil autorisé par son usage

**Lot :** 8

## Description

En tant qu’agent autorisé, je veux rechercher un outil par intention et obtenir une fiche d’appel vérifiable afin de savoir comment répondre à un besoin sans exécuter l’outil par accident.

## Critères d'acceptation

- [ ] Une façade MCP retourne uniquement les outils disponibles dans le périmètre courant avec cible logique, nom exact, description, schéma d’entrée et exemple d’appel.
- [ ] La recherche de découverte ne déclenche jamais l’outil ; une exécution exige une seconde commande via la passerelle.
- [ ] Les paramètres manquants sont signalés ; plusieurs candidats autorisés sont présentés avec leur critère de choix ; aucune correspondance est explicitement indiquée.
- [ ] Un accès révoqué retire le candidat et une ancienne fiche ne permet pas de contourner le contrôle lors de l’appel.
- [ ] Avant exécution, la passerelle résout la cible, valide schéma, droits, révision et compatibilité d’accès ; le résultat est attaché à l’étape et journalisé.
- [ ] Une indisponibilité de la façade ou de la passerelle ne crée pas de chemin d’accès direct de secours depuis le harnais.
- [ ] La façade résout chercher_outil depuis tools/list et distingue absence, ambiguïté et argument manquant. Les ressources et les outils `chercher_skill` et `lire_skill` respectent les versions épinglées.

## Tests automatisés

- Test unitaire : classement filtré, outil absent, schéma invalide et champ manquant.
- Test d’intégration : découvrir sans exécuter, révoquer l’accès puis refuser l’appel d’une ancienne fiche.
- Test E2E : découvrir un outil de comparaison, vérifier qu’aucune tâche ne démarre, puis l’appeler explicitement et retrouver son résultat.
- Test de régression : retirer un outil après sa découverte, contrôler le refus et demander une nouvelle résolution.

## Documentation

- Documenter les façades activées, les noms et schémas applicatifs ainsi que le processus de révocation.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), MCP-01, MCP-02, GW-02.

## Valeur utilisateur

Un agent peut sélectionner un outil sans charger tout le catalogue ni transformer une intention de recherche en action implicite.

## Dépendances

- [Story #010](../010/story.md) — Suivre un workflow logiciel versionné.
- [Story #021](../021/story.md) — Gérer les secrets d’intégration dans un portefeuille local.
