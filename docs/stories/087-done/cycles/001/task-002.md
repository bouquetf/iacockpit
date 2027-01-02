# Tâche 002 · Service et reprise

Base 4406f0edffcdc851df7b02df3bf63981b093ad1e, 2 janvier 2027, heure de Paris. Critères C1 à C4 de la [story](../../story.md). Empreinte de la [tâche](../../story/task-002-done.md) a4ea35a4b2685cc9abe4d5403d29b6018dab3133ec8ac115504ce301226f8bdc.

a872, réalisation entre 14 h 20 et 14 h 28. La commande initiale était absente (code 1). La relecture a détecté pendant la réalisation une indisponibilité après modification des références du moniteur. Échec reproduit sur test_ref_change_retires_the_original_listener (code 1), puis 16 tests réussis en 14,882 s avec `python -B -m unittest -v ci.test_issuer` (0). Python 3.13 sous Windows, répertoires temporaires avec permissions adaptées après un refus du bac. Le premier essai a laissé 13 répertoires temporaires vides selon l’auteur. Compilation en mémoire réussie.

| Source | Objet Git |
| --- | --- |
| ci/issuer.py | 8a920f676ea4d551254567fbd7a35367a4b34278 |
| ci/issuer_policy.py | 744ca7b057e451b1772b8a4fc8e6c31fc5569094 |
| ci/test_issuer.py | 23ebc91c739eb6ef1e51dec43e302fb6916695eb |

r872, relecture indépendante de 14 h 26 à 14 h 28. Vérification en mémoire de la restitution du port sur changement de configuration et du refus persistant en SQLite. Avis favorable avec réserve sur le délai du client de la PR #106, traité séparément sur cette branche. Aucune délégation supplémentaire, modèles et coûts non attestés.

## Sondes du coordinateur

- Environnement temporaire du client #106, preuves de PromotionFixture, mTLS réel en boucle locale sur port éphémère. Jenkins et autorité indépendants simulés. Seul le contrôle des droits administratifs positifs a été remplacé pour la qualification synthétique. Le refus des droits inadéquats a son propre test Windows.
- Essai de démarrage et réutilisation, puis renouvellement du mandat et révocation, sur deux processus Python isolés. Le répertoire et les droits de l’autorité, le port et le profil ont été substitués dans le banc. Les processus libèrent leur port et s’arrêtent avec code 0. Le refus suivant ne relance aucun serveur.
- Sur le poste, le diagnostic limité à la préparation et au contrôle du mandat renvoie le code 2 et signale son absence. Aucun échange d’attestation réelle et aucun lancement de service permanent. Les pièces et les décisions d’exploitation relèvent du vérificateur indépendant.
