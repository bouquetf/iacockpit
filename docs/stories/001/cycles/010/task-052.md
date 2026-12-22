# 052 — Schéma canonique du client

Sur a9341fc avec travail local. Missions schema et schema2 (fix_contrat), inc52 et inc52b (qa_increment), r52 et r52b (qa_regression). Les sources applicatives isolées sans src/test ont produit le même JSON via HTTP et via le JAR, sans servers. Avant correction, les deux copies modifiaient trois fichiers sur 34 (runtime.ts et deux guides). Une resérialisation JSON modifiait en outre l’ordre des réponses.

Le générateur et normalize-client.mjs appliquent uniquement si nécessaire l’origine locale de référence sans réordonner les clés. Le client conserve son origine courante. Sur la reprise ciblée, quatre tests Vitest dans generation.test.mjs pérennisent les contrôles du défaut, de l’ordre, du serveur explicite et du maintien d’un nouveau champ. Les quatre échouaient avant extraction. Aucun fichier généré édité manuellement.

Sous build/validation/api010, les deux copies ont passé `npm.cmd --prefix web run generate:api`, puis check, lint, test et build, codes 0, 43 tests par copie. Comparaisons des 34 fichiers de chaque copie contre la référence hors fins de ligne et entre copies au strict, code 0. Une altération de ProjectDTO est détectée. Voir beforeA.diff, beforeB.diff, drift.diff, explicit.diff et schema2*. Sur le projet courant, les quatre commandes web sans régénération réussissent, 44 tests. Aucune alerte à la volée sur les trois fichiers.

Le générateur 7.28.0 signale le support bêta OpenAPI 3.1 avant et après changement. Garder la notification visible. La documentation devra identifier la source applicative hors tests pour la génération à la livraison. La preuve du profil complet reste attendue.

Après la relecture r52b, nouvelle sonde du coordinateur avec schema2.mjs sur la copie A contre B. Les générations drift, explicit et jar ont donné 0. Les comparaisons ont respectivement donné 1, 1 et 0 comme attendu. Voir proof-drift.diff, proof-explicit.diff et proof-jar.diff.
