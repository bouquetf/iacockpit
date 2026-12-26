# Protocole local

Avis n. Windows, Python 3.13.7 standard, données fictives, dossier temporaire dédié par test, aucun service, trois répétitions sans préchauffage sur scénario identique avant/après, deux demandeurs maximum. Limite de cinq minutes pour les sondes ciblées. Conserver les observations dans le reçu puis les vérifier en audit.

- N1 C2 C3 C6, qa_increment et revue. Zéro réutilisation invalide, une réservation pour deux demandes, zéro promotion et zéro écriture externe sur service partagé.
- N2 C1 C4, revue. Aucune relance sans progrès même sur une nouvelle série. Refus explicite ou couverture complète en cas d’incertitude.
- N3 C5, qa_increment. Horloge simulée, zéro écart sur les intervalles en chevauchement. Séparer appels simulés et temps réellement mesurés en ms, dispersion exploratoire sans seuil de latence. Aucune extrapolation à Jenkins.

Tout échec requis empêche la clôture. Aucun nouveau flux réseau, identité applicative ou changement visuel. Accessibilité UI et charge de production hors périmètre.
