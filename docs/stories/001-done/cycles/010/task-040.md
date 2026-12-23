# 040 — Couverture IntelliJ insuffisante

Sur a9341fc, mission inspect (fix_outillage) puis reviewide (qa_statique), en lecture seule hors preuves. Aucun changement de code, de profil ni de base. Le profil Project Default déclare JvmTaintAnalysis au niveau WARNING et le projet indique temurin-25, langage 21.

Le relevé local `build/validation/ide010/diagnostics.json` contient les réponses de get_file_problems avec errorsOnly=false sur les cinq migrations et IdempotencyKey.java. Les cinq diagnostics SQL de l’audit précédent ont disparu. La résolution de actor_id échoue encore à la ligne 16. La source DDL IA Cockpit Flyway figure dans le projet. Le connecteur ne permet pas son introspection en mode connexion réelle. Ne pas modifier le mapping ni lancer de migration sur la base de travail pour résoudre un diagnostic IDE.

Le connecteur ne fournit pas Inspect Code et la fenêtre native n’est pas accessible à l’automatisation. Les relevés à la volée ne certifient ni les plugins, ni l’indexation, ni le profil complet. Il manque le rapport XML sur le périmètre initial et son delta, ainsi que les témoins sur copie. Pas de clôture de 040 ni des vérifications qui en dépendent.
