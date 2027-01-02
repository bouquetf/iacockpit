# Tâche 001 · Préparation de l’identité

Base 4406f0edffcdc851df7b02df3bf63981b093ad1e, 2 janvier 2027, heure de Paris. Les critères C1 et C4 de la [story](../../story.md) portent sur la préparation technique sans habilitation. Le [prompt](../../story/task-001-done.md) conserve son empreinte c6f92d9e0d80e2e6207beeed271efb02dd7367964b9716081100a6b16071e3dc.

a871, réalisation à partir de 14 h 15, Python 3.13, OpenSSL, Git et outils de droits Windows. Avant ce changement, aucune commande du projet ne préparait cette identité. Les certificats sont générés sous un profil privé, avec une clé d’autorité temporaire chiffrée, supprimée avant publication. Aucun droit d’émission créé. Modèles et coûts non attestés.

La sonde du coordinateur a lancé simultanément deux processus indépendants sur un profil Windows éphémère. Deux retours 0, puis troisième retour 0 avec les mêmes contenus et dates. Après révocation, code 2 et dossier inchangé. Aucun secret dans la sortie. L’essai distinct sur l’hôte a préparé une identité inactive et retrouvé cinq fichiers inchangés au second appel. Pas de clé temporaire dans l’installation. Aucune preuve de production lue ni émise.

Durée de réalisation d’environ cinq minutes. La commande initiale était absente (code 1). Après modification, neuf tests réussis en 22,652 s avec `python -B -m unittest -v ci.test_issuer_identity`, code 0, compilation réussie. Objets ci/issuer_identity.py 512f16723c3991415f7b70e256c6e87425845537 et ci/test_issuer_identity.py e0d3f497d02f100749fbd1e75bcf9c4809f25882. Le contrôle final en lecture seule retrouve l’identité de l’hôte sans régénération.

r871, relecture à partir de 14 h 18, environ deux minutes. Avis favorable après vérification des derniers objets. Responsabilités séparées et couverture des refus. Réserves sur le répertoire parent Windows, l’arrêt brutal pendant la génération et les tests d’expiration et d’autorité étrangère. Chemin Linux non exécuté. Le contrôle du mandat et la disponibilité du service relèvent de la tâche 002.
