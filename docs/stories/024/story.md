# Story #024 : Effectuer une recherche Web explicitement autorisée

**Lot :** 8 — extension activable par projet

## Description

En tant qu’utilisateur, je veux demander explicitement une recherche Web via un connecteur autorisé afin de distinguer les informations externes des connaissances locales.

## Critères d'acceptation

- [ ] La recherche Web n’est activée que pour un projet et une demande autorisés ; une recherche interne infructueuse ou un mode hors ligne ne déclenche aucune requête externe.
- [ ] La passerelle transmet au connecteur uniquement les requêtes permises ; les sorties réseau sont limitées à l’adaptateur activé et aucun agent ne contourne cette frontière.
- [ ] Chaque résultat présente clairement son origine Web, titre, URL, extrait et date de consultation ; l’ouverture conduit à l’URL citée.
- [ ] Une preuve durable n’est conservée que selon les droits autorisés, avec référence, date et passage consulté ; une assertion tirée du Web reste proposée jusqu’à confirmation.
- [ ] L’indisponibilité du fournisseur est visible et ne remplace pas silencieusement les résultats par des réponses non sourcées.
- [ ] Les secrets du fournisseur proviennent du portefeuille et ne figurent ni dans les journaux ni dans les contenus affichés.

## Tests automatisés

- Test unitaire : provenance, date et statut d’une assertion issue du Web.
- Test d’intégration : aucune sortie réseau sans demande/projet autorisé, puis requête via connecteur et secret protégé.
- Test E2E : rechercher hors ligne sans contacter le fournisseur, puis effectuer une recherche autorisée et ouvrir l’URL.

## Documentation

- Documenter les fournisseurs/configurations activés, les droits de sortie réseau et le traitement des preuves Web.
- Référence : [architecture de référence](../../reference/specification-cockpit-local.md), WEB-01 et opérations de recherche Web.

## Valeur utilisateur

Les informations externes sont consultables à la demande avec leur provenance, sans confusion avec une connaissance locale ni fuite implicite.

## Dépendances

- Stories #010 et #011 — catalogue de sources et connaissances avec provenance.
- Story #021 — exposition contrôlée des outils.
- Story #026 — stockage des identifiants du fournisseur, si nécessaire.