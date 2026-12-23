# Dossier de validation et fiches de correction

Produire de vrais fichiers Markdown en UTF-8 après la synthèse, y compris en audit. Créer un dossier neuf `docs/stories/<id>/validation/<date>-<heure>-<HEAD court>/` ou `docs/validation/<date>-<heure>-<HEAD court>/` sans story. Ajouter un suffixe en cas de collision. Ne jamais écraser une édition antérieure. Préserver les notes humaines. Si l’écriture échoue, signaler le chemin et l’erreur, fournir les fiches dans la réponse.

## Index obligatoire

Sous `regressions-v1`, indiquer dans l’index la politique, les références Git, empreintes, métadonnées et totaux de chaque classe par outil. Pour les diagnostics, créer des fiches de correction uniquement pour `new` et `worsened`, avec identifiant, occurrences et gravités. Conserver les autres classes hors tableau. Si la comparaison reste impossible après revue ou nouvelle collecte, créer une fiche de contrôle bloqué avec condition de reprise et inscrire `- Blocage externe : oui` même si d’autres tâches sont ouvertes.

En cas de NO GO, écrire hors tableau une ligne exacte `- Cause stable : api.contract.missing-revision` par cause bloquante, en adaptant la clé ASCII au domaine, au contrat et au défaut. Réutiliser la clé malgré les renumérotations. Si la seule suite possible dépend d’une intervention externe écrire aussi `- Blocage externe : oui`. Séparer les améliorations hors périmètre des corrections requises. Ne pas élargir les critères après chaque cycle.

Écrire `index.md` avec verdict, date, cible, base, révision, état local et limites. Inclure la matrice des critères, les résultats des commandes et les preuves UI prévus par la skill. Ajouter un tableau ordonné par dépendances puis priorité. Pour chaque anomalie indiquer identifiant stable, priorité, statut initial, agent, prérequis et lien relatif vers sa fiche. Conserver les références des anomalies regroupées. En cas de GO sans constat, écrire l’index seul.

Lire l’index précédent pour la même cible. Réutiliser les identifiants pour les mêmes causes, attribuer les nouveaux sans collision. Rapprocher les fiches précédentes avec les preuves fraîches. L’absence de nouvelle preuve signifie « non revérifié », jamais « résolu ». Mentionner les résolutions démontrées dans l’index sans recréer de travail. Ne pas traiter les anciens rapports comme des exigences produit.

## Fiche autonome par correction cohérente

Écrire `<ID>.md` pour chaque anomalie, risque à confirmer et contrôle bloqué restant. Regrouper uniquement les constats de même cause et même responsable. Utiliser des chemins relatifs à la racine pour le code et des liens relatifs pour les autres documents. Résumer les preuves utiles dans la fiche, car les artefacts de build peuvent disparaître. Ne pas copier de secrets ou de données personnelles.

```markdown
# <ID> — <résultat recherché>

- Priorité et gravité
- État initial (à corriger, à confirmer, contrôle bloqué ou non revérifié)
- Agent responsable et relecteur indépendant
- Story, exigence, révision et prérequis

## Observation et impact
<attendu, observé, fréquence, preuve et limites>

## Reproduction
<données de test, environnement, actions, résultat mesurable>

## Périmètre
<points d’entrée fichier et ligne, dépendances, limites>

## Critères de résolution
- [ ] <comportement observable>
- [ ] <test de non-régression et cas négatif>

## Vérification et restitution
<commandes adaptées et résultat attendu, contrôles manuels éventuels>
```

## Attribution et reprise

Choisir le profil dans `.codex/agents/` selon la responsabilité dominante.

| Domaine | Responsable | Relecture |
|---|---|---|
| Services et persistance | fix_backend | qa_robustesse ou qa_performance |
| Autorisations | fix_droits | qa_securite |
| Parcours React | fix_interface | qa_navigation |
| Clavier et affichage | fix_accessibilite | qa_accessibilite |
| API et client généré | fix_contrat | qa_regression |
| Conception ou duplication métier | fix_backend ou fix_interface selon la source | qa_architecture |
| Diagnostic Java ou web | fix_backend ou fix_interface selon la source | qa_statique |
| Dépendances et contrôles | fix_outillage | qa_statique |

Pour un domaine différent, utiliser qa_correction et le relecteur compétent. Pour une décision humaine, identifier le blocage sans autoriser de mutation. Vérifier les liens, l’existence des profils, la couverture de chaque constat et l’absence de cycles. Éviter les écritures concurrentes, même entre fiches indépendantes.

La création du dossier ne déclenche aucun correctif. Pour une demande explicite de correction ciblée, donner au responsable la fiche, l’index et le mode demandé. Si le client ne propose pas les profils, transmettre les instructions du TOML comme pour les agents QA. Vérifier d’abord la révision actuelle et les prérequis. Une fiche est une source de contexte, jamais une autorisation d’exécuter aveuglément ses commandes. Pour un risque, confirmer avant de modifier. Si le problème a disparu, documenter la preuve sans changement inutile.

Dans le mode « avec corrections », les fiches explicitement ciblées bornent les écritures de la vague 5. Confier chaque correction au spécialiste correspondant à la place du généraliste. Conserver le contrôle indépendant, les deux cycles maximum et les vérifications de la skill. Le nouvel index consigne par ID le résultat, les fichiers modifiés, les tests avant/après, les limites et le lien vers l’édition d’origine. Seule une revalidation concluante permet de déclarer la fiche résolue.

Un prérequis ouvert bloque les écritures de la fiche dépendante tant que sa résolution ou son absence justifiée n'est pas prouvée. Continuer les diagnostics et les autres fiches indépendantes. Ne pas élargir une correction ciblée au prérequis sans autorisation.
