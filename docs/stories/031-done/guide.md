# Contrôles communs des projets et des actions

Le [guide utilisateur](../../functional/031.md) décrit la reprise après un échec. La [conception](conception.md) précise les frontières des modules. Les preuves et leurs limites se trouvent dans l’[audit du cycle 005](validation/2026-12-24-1511-e1d4fa6/index.md).

## GW-01 · Droits et frontières

Les routes HTTP passent par SecurityGateway. Le module gateway résout les ressources et opérations connues et applique la politique. Il dépend des identifiants, révisions et références définis dans foundation. Le serveur fournit les adaptateurs CDI et les transactions. Les modules métier échangent une référence de projet sans partager d’entité persistée. Un alias inconnu est refusé avant tout appel aux dépôts.

Les deux chemins de lecture d’une action doivent protéger de la même façon la référence de son projet principal. Action lit la clé du projet et le propriétaire dans la même requête. Si le projet appartient désormais à un autre acteur, les deux lectures retournent 404 sans exposer de valeur ni de révision.

## GW-02 · Indisponibilité

Si le service d’autorisation est indisponible, l’opération s’arrête avec une réponse 503 vide. Le parcours de test active cette panne uniquement dans l’image isolée. Vérifier la révision inchangée, le maintien de la saisie et la réussite du nouvel essai après rétablissement. Les tests de la passerelle contrôlent aussi l’absence d’interaction avec les dépôts pendant la panne.

## CONC-01 · Révision et rejeu

Pour deux commandes concurrentes sur la révision 7, une seule peut passer à 8. L’autre reçoit 412 et la révision courante. Une mutation réussie valide dans une même transaction le résultat, l’audit et l’événement. Une panne avant validation doit tout annuler. La reprise peut alors réussir une fois.

Un rejeu de la même commande autorisée retrouve son résultat initial sans nouvelle mutation. Les droits sont vérifiés de nouveau. Une modification sans effet conserve sa révision et ne produit aucun événement de mutation. FreshMutationTest et UpgradedMutationTest exercent le cas sur une base vide puis sur des données migrées depuis la version 1.3.0.
