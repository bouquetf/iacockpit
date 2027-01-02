# Conception du correctif #082

## Décision proposée

Fournir Git dans l’étage final de [l’image du runner](../../../../../ci/runner/Dockerfile),
après la copie des caches et avant `USER node`. Conserver les versions de Java 25
et de Node, les empreintes des outils et les limites existantes. Installer le
paquet minimal de la distribution depuis une source authentifiée. Vérifier la
version et les empreintes des archives et dépendances avant installation hors
ligne. Documenter l’origine, la licence GPLv2, le renouvellement des versions et
la variation de taille. Une archive manquante ou altérée arrête la construction
(CA1). Le correctif local préexistant est une piste à relire. Ses versions et
ses empreintes devront être vérifiées à nouveau.

Une fois passé sous l’utilisateur du runner, lancer sans réseau une sonde
`git init --bare`, écriture et relecture d’un objet synthétique (CA2). Une
erreur doit signaler la dépendance indisponible avant de lancer Gradle. La
sonde du dépôt historique de #026 seule ne sollicite pas le journal de #036.
Exécuter les cas réels et la suite Java complète (CA3). Ne transmettre aucun
dépôt du poste, accès privilégié ni identifiant à l’image.

## Utilisation et reprise

Le courtier choisit déjà l’image par identifiant immuable. Relever cet identifiant
dans le manifeste du nouveau build et comparer les rapports (CA4). L’image sert
aussi à lancer le paquet pour le contrôle navigateur. Préserver la qualification
de ce parcours et le choix indépendant de l’image TEST. Si la construction ou la
qualification échoue, garder l’image de référence, conserver le rapport expurgé
et corriger la recette. Une bascule ou un retour arrière sur un service partagé
exige un mandat séparé et une fenêtre libre. Ne jamais modifier les résultats
antérieurs.

Installer Git sur l’hôte ne modifie pas le conteneur. Monter le binaire du
poste rendrait les tests dépendants de son environnement. Écarter ces options
et conserver les assertions Git réelles. Aucun contrat REST, état d’interface,
modèle de données ou mécanisme de migration ne change.

## Compatibilité des entrées de confiance

Le fichier `web/package.json` diffère entre le témoin `bf0c614` et
`4406f0e`. La recette historique de `ci/runner/prepare.py` produit donc
un inventaire incompatible avec la cible avant même le premier test.
Maintenir ce témoin. Pour le profil courant, partir d’une source de préparation
approuvée dont les entrées contrôlées correspondent à la cible, avec une
étiquette distincte. Comparer les contrôles de `/opt/controls.sha256` et du
wrapper. Si une entrée diffère, refuser le lancement et indiquer le chemin.
Ne jamais alimenter l’acquisition connectée depuis une PR non revue. Réutiliser
la procédure existante si elle assure cette correspondance.
