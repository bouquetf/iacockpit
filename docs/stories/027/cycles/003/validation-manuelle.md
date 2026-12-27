# Validation manuelle de #027 — fiche à remplir sur le build retenu

**État initial — à réaliser.** Les essais automatiques sur des branches synthétiques ne sont pas une attestation humaine. Ne réutiliser ni leur identifiant ni un ancien rapport vert. Le coordinateur prépare une instance isolée et lance le navigateur. Le relecteur humain réalise les manipulations et consigne ses observations. Prévoir deux projets fictifs A et B et une action de test, sans données personnelles.

## 1. Identifier ce que l’on teste

| À renseigner avant le premier essai | Valeur observée |
|---|---|
| Date, rôle du relecteur, système, navigateur, version du lecteur d’écran | À compléter |
| Job et numéro Jenkins, tentative, version du pipeline | À compléter |
| SHA cible, SHA source, SHA testé, phase retenue | À compléter |
| SHA-256 du manifeste et du paquet effectivement servi | À compléter |
| URL locale temporaire, durée autorisée et responsable de l’arrêt | À compléter dans le dossier privé |

Vérifier la description terminale Jenkins, le manifeste et les deux pointes Git. En divergence, choisir le paquet sous `combined/`. L’empreinte du paquet servi doit correspondre à celle du rapport navigateur. Si l’installation a été détruite, le paquet reconstruit, la cible déplacée ou le build changé, suspendre la revue et demander une nouvelle session. Ne pas utiliser l’application de développement.

### Préparer une session de revue

Le coordinateur vérifie les images immuables `CI_RUNNER_IMAGE` et `CI_BROWSER_IMAGE` sur l’hôte de confiance. Pour la pile jetable de cette tâche, depuis la racine du worktree, lancer dans un terminal privé

```powershell
python -B -m ci.qualify_probe 97325e7bd8df14c89da8e64073d6458e58071605 --concurrency --review-seconds 1800
```

Cette commande crée de nouvelles branches témoins. Pour examiner une copie en échec, utiliser à la place `--copies 2 --review-seconds 1800` et vérifier que les preuves sont lisibles. Le mode concurrent n’ouvre la fenêtre qu’après succès. La sonde permet de relire **les archives** du dernier build combiné durant 30 min après les mesures. Elle ne maintient pas le serveur applicatif ni le navigateur. Avant de lancer la sonde, prévoir un environnement graphique isolé de confiance avec lecteur d’écran permettant de servir les octets du paquet vérifié sur base jetable. Cette capacité reste à fournir. Aucun port de l’application ne doit être publié. En son absence, consigner « non vérifié » pour la partie interactive. Ne jamais approuver une reconstitution avec un autre paquet.

Dans un deuxième terminal privé, reporter les valeurs de `$env:CI_HOME` et `$attempt` affichées par la sonde, puis générer le canevas

```powershell
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --requirements $attempt | Set-Content -Encoding utf8 "$env:CI_HOME/inspection-inputs.json"
```

## 2. Observer sans corriger le focus

Pour chaque ligne, relever **réussi / échoué / non vérifié**, navigateur, largeur, zoom, mode de saisie, action, résultat observé et référence d’une preuve expurgée. Un contrôle non vérifié reste en attente. Ne pas forcer le focus via la console ni cliquer pour récupérer le clavier. Refaire les parcours à 1 280 et 390 px, vérifier la redistribution à 320 px et le zoom natif à 200 %.

| Essai | Manipulation | Résultat attendu |
|---|---|---|
| Navigation | Depuis le chargement, utiliser uniquement Tab, Maj+Tab, Entrée et les flèches. Sélectionner A puis **Edit Project**. | Ordre logique, focus visible sans piège, champ **Name** actif. Aucun contrôle essentiel accessible seulement au survol. |
| Annulation | Modifier **Name**, utiliser **Cancel Project Edit**, rouvrir l’édition. | Retour du focus à **Edit Project**, nom initial conservé. |
| Échec puis reprise | Sur l’instance de test, faire simuler par le coordinateur une unique réponse 503 au prochain PATCH du projet. Enregistrer, puis réessayer après rétablissement. | Erreur annoncée, brouillon conservé, focus visible et reprise accessible. Après **Project saved.**, focus sur **Edit Project**. Noter précisément où le focus aboutit en cas d’écart. |
| Double clic | Au pointeur, double-cliquer sur **Save Project** pendant une réponse retardée. Actualiser. | Une seule modification et une seule révision supplémentaire. Aucune duplication. Retirer la simulation après essai. |
| Conflit | Modifier la même action dans deux sessions isolées. Enregistrer dans la seconde puis dans la première. Vérifier le brouillon avant **Save draft over current version**. | Conflit annoncé avec valeur courante, brouillon intact et remplacement uniquement sur demande. |
| Liaison | **Link to another project**, choisir B dans **Select Target Project**, puis **Confirm Link**. Passer de B à A et actualiser. | Focus sur **Create New Action** après liaison. Action persistée, visible dans les projets attendus. |
| Zoom et contraste | Régler le vrai zoom du navigateur à 200 %, parcourir formulaires, alertes et dialogues. Examiner texte, boutons et indicateurs de focus sur les fonds réels. | Aucun libellé tronqué, bouton inaccessible ou défilement horizontal injustifié. Relever les contrastes mesurés et toute difficulté. Le facteur de pixels simulé ne valide pas ce point. |
| Lecteur d’écran | Activer le lecteur d’écran de référence. Refaire édition, erreur, succès, conflit et liaison. | Nom, rôle et état intelligibles, annonce de l’erreur, de l’attente et du succès sans changement de focus artificiel. Noter les annonces réellement entendues. |
| Contrôles axe | Ouvrir le rapport du même paquet et examiner chaque règle incomplète dans son état et sa largeur. | Pour chaque règle, décision humaine et justification. Si le compteur vérifié est nul, conserver le motif fourni par le canevas. |

## 3. Examiner les preuves et décider

- Sur le registre de test, comparer la tentative interrompue, son enfant et une combinaison invalide. Vérifier qu’un retour Jenkins vert isolé ne vaut pas autorisation de promotion. Ne pas reprendre de registre de production pour ces essais.
- Relire les synthèses à 80 et 120 colonnes après un échec et son rejeu. Distinguer les deux tentatives et leur parenté. La perte d’agent doit afficher `runner or admission unavailable`, sans exception interne, donnée brute ni secret. Vérifier l’absence de paquet publié sur l’échec.
- Comparer les inventaires réellement couverts par javac, Checkstyle, TypeScript, ESLint et IntelliJ **Project Default** entre le parent cible et le SHA testé. Conserver versions, profils, commandes, durées et empreintes. Examiner aussi les alertes faibles, tout classement ambigu et les règles grammaticales. Une comparaison incomplète interdit de conclure.
- Vérifier les mesures indépendantes de la même installation. Détection sous 60 s depuis la modification de référence, une exécution par branche au maximum, deux au total, 30 minutes cumulées au maximum par tentative. Vérifier l’absence de saturation, d’accès croisé, de marqueur divulgué et de résidu après arrêt.
- Dans le canevas privé, renseigner `manual.nativeZoom200`, `manual.screenReader`, `manual.focusAndContrast` et `manual.incompleteAxe`. Réserver `PASS` aux observations favorables réelles. En cas d’échec inscrire `FAIL`. Si l’observation est impossible, ne pas remplir à sa place. Si aucune règle axe ne reste incomplète, ne pas remplacer le motif fourni par le canevas. Conserver les preuves privées, sans jeton, DOM brut ni capture nominative.
- Le relecteur indépendant contrôle le fichier final `reviews/<tentative>.json` et communique son SHA-256 exact par un canal distinct après approbation. Le coordinateur recontrôle les pointes puis applique la [procédure CI](../../../../../ci/README.md#revue-indépendante). Seul `Promotion PASS` (0) confirme l’éligibilité locale à cet instant. `FAIL` (1) indique un échec et `BLOCKED` (2) une preuve insuffisante. Aucune fusion ni publication automatique.

Après les prérequis de la tâche 003 et réception du condensat approuvé dans `$approvedDigest`, exécuter dans la même fenêtre de revue

```powershell
python -B -m ci.evidence --config "$env:CI_HOME/monitor.json" --promotion --review-sha256 $approvedDigest $attempt
```

**Clôture de la session** — relever la décision, les anomalies et les contrôles restants. Vérifier l’arrêt des seules ressources de l’essai. Rétablir le zoom et les réglages d’accessibilité d’origine.
