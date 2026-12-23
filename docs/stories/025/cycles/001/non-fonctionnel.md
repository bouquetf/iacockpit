# Protocole avant réalisation

Windows, données synthétiques, versions et commandes à joindre au rapport de validation. Une passe courte par incrément puis vague 4 en série. qa_robustesse vérifie la reprise, qa_securite les refus et la confidentialité, qa_performance les durées, qa_architecture les frontières. Consigner mesures brutes, écarts et nettoyage. Aucun nouveau parcours graphique.

CI-1 (C2–5, spécification CI locale) sur dépôt jetable après un échauffement, trois séries de deux révisions. Mesurer le maximum en secondes entre mise à jour et détection (<60), le pic actif (1 par branche, 2 global), le plafond de 1800 s par tentative avec test accéléré. Exiger zéro perte, doublon automatique, exécution interdite ou secret exposé. Diagnostic par tentative. Arrêter et nettoyer les ressources de test.
