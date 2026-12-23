# Contrat de preuve proposé pour #057 et #058

Ce contrat sert au découpage des deux stories. Le format de comparaison de #056 reste inchangé. Le producteur #058 décrit ce qu’il a examiné. Le consommateur #057 vérifie que cette preuve est encore applicable au contrôle demandé. Une preuve locale ne permet jamais de promouvoir un livrable.

## Exemple commun de test

Les valeurs ci-dessous sont synthétiques. Le test doit les remplacer par les valeurs calculées sur son jeu de données et son rapport avant de vérifier la preuve.

```json
{
  "version": 1,
  "control": "static-analysis",
  "origin": "index",
  "reference": "head-commit",
  "inputs": "index-tree-digest",
  "dependencies": "dependency-digest",
  "command": "command-digest",
  "tools": "versions-digest",
  "profile": "profile-digest",
  "environment": "environment-digest",
  "scope": "scope-digest",
  "complete": true,
  "status": "pass",
  "report": "report-digest"
}
```

Utiliser le même exemple des deux côtés. Vérifier la clé et le contenu du rapport, la complétude, le statut et la provenance. À identité égale, le cas complet doit permettre le réemploi. Supprimer le champ `report`, tronquer le fichier associé, changer le profil ou remplacer `index` par `worktree` dans la demande doit empêcher tout réemploi. Une preuve incompatible ou inconnue requiert un nouveau contrôle. Une indisponibilité persistante donne `pending` et appelle une revue.

Pour la synthèse destinée aux agents, ajouter les compteurs, les régressions localisées et les liens vers les rapports expurgés. Ne conserver ni contenu brut des sources, ni secret, ni chemin personnel. Les identifiants de mesure et les durées ne participent pas à la clé de réemploi.
