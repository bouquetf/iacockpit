# Préparer et réutiliser l’émetteur indépendant

Le service d’observation permet de lire des résultats. L’émetteur sert la
décision d’un vérificateur indépendant pour une tentative précise.
Une identité TLS permet de sécuriser la connexion entre deux processus.
Elle ne confère aucun droit de décider, de publier ni de déployer.

## Lancement automatique

Sur l’hôte de confiance, à l’entrée du parcours de livraison et à chaque
reprise exigeant un reçu, le coordinateur exécute la commande suivante
avec le fichier de configuration du moniteur de l’installation visée.

```text
python -B -m ci.issuer ensure --config CONFIG
```

Utiliser le code de contrôle qualifié et le profil privé de l’exploitant.
Ne jamais charger les modules du candidat sur l’hôte de confiance.
Le coordinateur vérifie l’identité locale, le mandat et la disponibilité
du service en HTTPS sur `127.0.0.1:9443`. Il conserve un serveur disponible.
Si le port est libre et le mandat valide, il démarre le serveur et vérifie
sa réponse. Il n’arrête aucun processus étranger et ne contourne pas un
refus. Aucun service Windows ni tâche planifiée à créer pour chaque PR.

Seul le code 0 de `ensure` confirme la disponibilité. Poursuivre le précontrôle
du client d’attestation puis suivre la [validation Jenkins](workflow.md#validation-jenkins-avant-fusion).
Le serveur reçoit la demande après succès, attend l’original du vérificateur,
puis contrôle les preuves. Un succès du précontrôle ne vaut pas reçu.
Les décisions de revue, de fusion et de mise en service restent distinctes.

## Préparation de l’identité

Le coordinateur peut préparer l’identité avant que le moniteur ou le mandat
soient disponibles. La même opération est intégrée à `ensure`.

```text
python -B -m ci.issuer_identity prepare
```

Prérequis de la préparation, Python 3.13, OpenSSL de Git pour Windows ou
`/usr/bin/openssl` sous Linux avec `renameat2`. Le profil et son dossier
`.iacockpit-ci` doivent être privés et protégés en écriture. Vérifier les
droits du parent Windows. Les droits du dossier d’identité et des cinq
fichiers sont contrôlés à la création et à la reprise.

- À la première exécution, création d’une autorité de transport locale et
  de deux certificats à usages distincts, valables 365 jours. La clé de
  signature temporaire est chiffrée, puis retirée avant la publication.
  Les cinq fichiers publiés dans `~/.iacockpit-ci/attestation-issuer` sont
  `ca.pem`, `server.pem`, `server.key`, `client.pem` et `client.key`.
- En cas de démarrages simultanés, un seul répertoire est publié. Les
  autres processus contrôlent l’identité gagnante. Une reprise avec la
  même identité ne réécrit aucun de ces fichiers.
- Une interruption avant publication peut laisser des restes temporaires.
  L’exploitant vérifie l’absence d’opération en cours et l’origine des
  fichiers avant tout nettoyage. Ne jamais importer un tel dossier comme
  identité, ni effacer une installation partielle pour lever un refus.
- Un marqueur `revoked.json` dans le dossier d’identité bloque le réemploi.
  Prévoir la rotation avant expiration avec l’exploitant indépendant.
  Une nouvelle identité exige une nouvelle liaison à l’autorité. Archiver
  séparément les décisions et réservations antérieures. Aucun changement de
  PR ni redémarrage ordinaire ne justifie une rotation.

## Habilitation et remise

L’administration indépendante contrôle un répertoire extérieur au dépôt
et interdit toute écriture au candidat, au client et à l’émetteur. Elle
établit une seule habilitation révocable par installation et par identité
qualifiées, dans sa fenêtre de validité. Le coordinateur ne crée jamais ce
mandat et ne copie aucun droit du service Docker. L’origine des décisions,
la séparation effective des rôles et les contrôles d’isolation doivent être
qualifiés avant activation.

Sous Windows, le chemin est `C:/ProgramData/IACockpit/attestation`.
L’administration protège ce répertoire, son parent et les fichiers.
Seuls SYSTEM et le groupe Administrateurs sont admis comme propriétaires
ou rédacteurs. L’émetteur s’exécute sans privilèges administrateur.
Sous Linux, utiliser `/etc/iacockpit/attestation` sous contrôle de root,
sans écriture du groupe ni des autres utilisateurs. L’émetteur s’exécute
avec un compte distinct sans droit d’écriture. Le registre d’admission
correspondant doit exister en version 7. Le service ne le migre pas.

Le mandat `mandate.json` identifie le but `strict-attestation-v1`, le dépôt
par la clé canonique du moniteur, la cible `refs/heads/master`, l’installation
de promotion et l’empreinte du certificat d’autorité. Il porte le statut
de qualification et les limites temporelles UTC en millisecondes.
Le service reçoit les décisions par un flux privé du vérificateur.
Son export `<tentative>.json` lie l’empreinte du mandat, la liaison exacte
de la PR, le verdict et sa fenêtre. Pour un verdict actif, il désigne
aussi l’empreinte exacte de la revue indépendante. Le dépôt ne fournit
aucune commande de création de ces décisions.

| Objet JSON | Champs obligatoires et exclusifs |
| --- | --- |
| Mandat | `purpose`, `repository` (`Config.key`), `target`, `installationSha256`, `caSha256` calculé sur les octets de `ca.pem`, `qualified` vrai, `issuedAtMs`, `expiresAtMs` |
| Décision | `mandateSha256`, `binding`, `state` (`ACTIVE`, `DENIED` ou `REVOKED`), `issuedAtMs`, `expiresAtMs`, et `reviewSha256` uniquement pour `ACTIVE` |
| Liaison | `pr`, `contextSha256`, `installationSha256`, `attempt`, `job`, `build`, `requestedSha`, `targetSha`, `testedSha`, `manifestSha256`, `packageSha256` |

Calculer les condensats des objets JSON selon [observations.digest](../../ci/observations.py).
Le vérificateur indépendant doit confirmer la PR et ses pointes à la source.
Il conserve ses originaux et dépose la décision seulement après les contrôles
requis sur la tentative. L’émetteur relit la revue privée par son empreinte
et vérifie la promotion sur les preuves locales. La commande ne produit ni
mandat, ni décision indépendante, ni revue d’origine.

Après habilitation, le profil client `~/.iacockpit-ci/attestation-service`
reçoit seulement `ca.pem`, `client.pem`, `client.key` et `installation.sha256`.
Toute divergence bloque le réemploi. Le registre `requests.sqlite3` de
l’émetteur conserve la liaison par tentative. Préserver ce registre.
Un refus ou une révocation enregistré reste définitif pour cette tentative,
y compris si un ancien export favorable est redéposé. Un nouveau contrôle
après correction exige une tentative distincte.

L’autorité peut révoquer le mandat avec `revoked.json` à côté de
`mandate.json`. Le serveur libère son port à l’expiration, à la révocation,
au renouvellement du mandat ou à un changement de configuration du moniteur,
après la demande en cours. Reprendre par
`ensure` après validation du nouveau mandat. Une autre installation nécessite
son propre profil ou une transition contrôlée.

## Traitement d’un blocage

| Constat | Responsable et reprise |
| --- | --- |
| Identité manquante | Le coordinateur prépare automatiquement l’identité puis contrôle de nouveau le mandat. |
| Identité partielle, modifiée ou révoquée | L’exploitant examine les droits, la rotation ou la révocation. Interdire la régénération silencieuse. |
| Mandat absent ou périmé | L’autorité indépendante établit ou renouvelle l’habilitation après qualification. Reprendre sur son signal avec la même identité valide. |
| Port occupé par un autre service | L’exploitant rétablit le service attendu. Aucun arrêt automatique du processus en place. |
| `PENDING` | Le vérificateur termine son travail. À la notification ou reprise de session, redemander la même liaison. |
| Refus ou révocation | Suspendre la demande. Seule l’autorité peut résoudre la cause. Conserver la décision et l’historique. |

Le coordinateur publie la cause et la condition de reprise dans le cockpit
sans secret ni duplication de question. Il ne relance aucun build pour
corriger l’installation. Continuer les autres tâches autorisées.
