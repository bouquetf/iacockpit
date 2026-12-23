# CI-1 — protocole Jenkins

Avant bascule, utiliser un projet Compose jetable, deux agents, deux branches synthétiques et un clone sans données privées. Distinguer acquisition des images et exécution courante. Sur Windows avec Docker Linux, consigner versions, empreintes, mémoire et CPU observés, démarrage et nettoyage. Ne toucher à aucune pile existante.

C2–C4, spécification CI locale. Après échauffement, trois séries de deux SHA. Mesurer en secondes de la publication de la référence à son admission, maximum sous 60 s hors arrêt. Vérifier la concurrence sur les intervalles réels des agents, au plus une exécution par branche et deux globalement. Contrôler le plafond de 1 800 s reprises comprises avec une expiration accélérée. Une sonde survivante ne doit ni libérer sa place à tort ni rester sans état d’expiration.

C1, C3 et C5. En vague 4, qa_robustesse teste arrêt concurrent, perte d’agent, recréation avec file et perte de réponse. qa_securite vérifie séparation et journaux. qa_performance vérifie les mesures. Zéro perte, doublon automatique, exécution interdite, fuite ou modification d’une autre pile. Un contrôle requis absent ou en échec bloque la validation. Archiver les données expurgées et les limites dans l’audit.
