# Préparer les consignes d’une étape

[Story 036](../../story.md) · [SKL-01](../../../../reference/specification-cockpit-local.md#dépôt-de-skills-de-prompts-et-de-règles) · [spécification](../../../../specification/specification.md)

Le profil #035 est modifiable et son schéma fixe les deux skills. Le projet seul ne permet donc pas de restituer une lecture passée. Conserver ce schéma. Dans workspace, le service applicatif de préparation, appelé par l’orchestrateur, reçoit projet, identifiant de tentative, étape et références demandées. Il vérifie les droits du projet côté serveur, déduit l’agent et le skill de proposition ou vérification, contrôle le SHA approuvé et lit au même commit un manifeste compagnon borné et validé par schéma. Aucune exécution, affectation, découverte MCP ou nouvelle route publique. Le journal est consultable via le service Java par projet et tentative. La présentation de session relève de #037 et la comparaison métier du lot 2.

CA1–2. Lire par identifiant règles obligatoires, prompt, procédure avec en-tête YAML et seules références explicitement admises et demandées. Refuser les chemins ambigus, modes non réguliers, documents incompatibles, surdimensionnés ou absents. Utiliser les primitives Git locales bornées de GitProfiles sans extraction. Ne jamais journaliser de contenu. Un ancien profil sans paquet reste sélectionnable et seule la préparation échoue.

CA3. Persister atomiquement par projet et tentative une liste ordonnée de lectures avec version initiale et agent (V1.7.0 additive). Rejouer sans doublon sous droits courants depuis cette révision, même après changement du profil courant. Si la révision est indisponible ou révoquée, erreur explicite sans repli. Conserver les objets approuvés dans Git évite une seconde copie des textes sensibles en base. Conflit si réemploi divergent. Retour applicatif au code antérieur en préservant la table et les données. Aucun changement de contrat HTTP, d’écran ou de dépendance.

## Contrat retenu après revue

L’orchestrateur choisit l’étape. Le résolveur vérifie la correspondance avec le profil via ProfileCatalog.require et les droits via SecurityGateway. Clé unique (projet, tentative), comparaison de l’étape et de la liste ordonnée avant sélection du profil courant. Doublons refusés, permutation divergente en conflit. Journal immuable, reprise du même ensemble dans le même ordre. Conserver les commits approuvés par références Git durables.

Dans skills/<skill>/instructions.yaml, champs fermés rules (1 à 8 identifiants), prompt (un identifiant), references (0 à 16 chemins relatifs sous references). Fichiers rules/<id>.md, prompts/<id>.md, SKILL.md, references/<chemin> du même paquet dans cet ordre. Limite technique de 16 Kio par fichier, 26 documents maximum hors manifestes. Le texte Markdown est inerte, aucun lien suivi. La recherche par identifiant suffit pour les deux agents du MVP.
