# Relations des brouillons · Limites et retours d’usage

## Limites constatées pour les utilisateurs

- La création et la relecture passent par l’API. Il n’y a pas d’éditeur de relations dans le cockpit. Après une création réussie, une définition différente nécessite un nouveau brouillon et une nouvelle clé.
- Les deux types doivent figurer dans le même brouillon. Une référence à un type d’un autre brouillon est refusée, même si ce type appartient au même projet. Le message ne distingue pas une cible inconnue d’une cible inaccessible.
- Les bornes comptent les cibles distinctes de chaque source. Les exemples sont des libellés fictifs. Ils ne créent pas de fiches, ne contrôlent pas les données actives et ne publient aucun modèle.

## Limites des preuves

L’inspection complète IntelliJ et la démonstration d’identité binaire entre deux constructions restent facultatives. Un schéma identique ne garantit pas des paquets identiques. Les tests isolés ne mesurent ni la charge réelle ni les effets d’une panne réseau prolongée.

## Hypothèses à observer en usage réel

Les indices des erreurs permettent-ils de retrouver facilement la source concernée dans un grand document ? Les utilisateurs ont-ils besoin de fixer aussi une limite dans le sens inverse ? La création d’un nouveau brouillon après un changement gêne-t-elle la comparaison des versions ? Ces questions restent à vérifier avant de proposer une évolution.

## Exemples de retours utiles

- « Avec trois relations et six exemples, je ne savais pas à quelle candidature correspondait le deuxième exemple. Voici un extrait fictif et le chemin reçu. »
- « Je peux limiter les entretiens par candidature. Je voudrais aussi savoir si un entretien peut appartenir à deux candidatures. »
- « Après une réponse perdue, voici dans quel ordre j’ai renvoyé la demande, si j’ai conservé la clé et quels statuts HTTP j’ai obtenus. »

Indiquez le résultat attendu, le résultat observé et les étapes reproductibles avec des noms inventés. Omettez les clés, les identifiants réels, les journaux bruts et les données personnelles. Ces retours pourront éclairer une future décision de périmètre.
