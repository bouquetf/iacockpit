# Identité canonique et transaction commune

Proposition du 23 décembre 2026 pour [ADR 001](../../../../architecture/adr-001-modules-gradle.md). Une seule application Quarkus. Le [cadrage](qualite.md) relie les trois critères aux essais.

## Modules et droits

C1. L’application assemble gateway et foundation. La dépendance gateway → foundation reste à sens unique. Garder HTTP, CDI, JPA et le choix de l’acteur côté serveur. Les valeurs ResourceId(kind, UUID), Revision(long) et ProjectRef(UUID id, Revision revision) et le port ProjectReferences.requireAccessible(UUID) ne transportent aucune entité. L’adaptateur projet actuel implémente le port repris par 032. Les actions le consomment pour les rattachements en vue de 033. Éviter la dépendance directe à ProjectService et l’import inverse. Le serveur compose les routes transversales.

C2. La politique de gateway accepte une liste fermée de types, opérations et alias. Distinguer collection et objet. Un projet consulté directement ou lors d’un rattachement et une action lue directement ou via son projet gardent chacun leur identité, leurs droits de lecture et leur révision. Contrôler aussi les droits propres à l’opération et aux ressources liées. Aucun accès direct aux adaptateurs depuis une route. L’acteur vient exclusivement du serveur. Maintenir le filtrage par propriétaire. Refuser toute identité inconnue et toute indisponibilité, sans recours direct. Une panne simulée doit être interne au test et absente du contrat public.

## Transactions et compatibilité

C3. Conserver la validation If-Match HTTP, la clé liée à l’acteur et le verrou de rejeu. Réautoriser avant restitution de la réponse initiale, même après modification ultérieure. Pour une commande neuve, vérifier la révision canonique via la politique, conserver @Version et forcer le flush du parent pour les liens. Persister mutation, résultat, audit et événement durable dans la même transaction. Une défaillance annule tout. Migration Flyway additive V1.4.0, unicité par type, identité et révision, sans recopier de secret ni le corps des requêtes. Préserver les réponses historiques. Ne pas produire d’événement au rejeu.

Maintenir statuts, DTO, ETag et Location de 001, y compris 400 et 428 sur précondition, 403 sur refus explicite, 404 sur ressource masquée, 409 sur clé incompatible et 412 sur conflit avec version courante. Panne technique en erreur serveur contrôlée sans révéler la ressource. Conserver les brouillons, distinguer chargement, erreur et liste vide. Vérifier alerte accessible, focus et reprise au clavier à 320 et 1280 px, confirmation explicite pour remplacer une action.

Des contrôles dispersés divergent entre alias. Un service réseau indépendant complexifierait la transaction atomique. Conserver le monolithe modulaire et les contrôles d’architecture. En retour arrière, garder la table additive, interrompre les écritures pendant la bascule et signaler toute période sans production d’événement.

## Arbitrage après revue

Le port ProjectReferences de foundation retourne ProjectRef. L’adaptateur du domaine projet actuel puis 032 masque les projets absents ou inaccessibles selon le même contrat 404, sans exposer de données. Le contrôle partagé des révisions reste doublé par la protection concurrente en base. Un PATCH sans modification garde sa révision et son résultat rejouable, sans nouvel audit de mutation ni événement. GW-01 et GW-02 sont transposés aux alias locaux, sans anticiper NAS, MCP ou indexeur.
