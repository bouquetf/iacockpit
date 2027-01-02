# Coordination sur le poste de confiance

Le répartiteur hors ligne observe les événements et exécute ses opérations
connues. Il ne dispose ni du compte Codex ni des droits du coordinateur.
Un passage planifié de Codex sur le poste lit le cockpit via IAFlow et
consulte une liste privée et explicite de travaux autorisés. Un échec de
lecture ou une donnée ambiguë suspend le travail concerné.

Une règle décrit une seule attente. Pour une dépendance, vérifier le master
publié, la clôture de la story requise et les sources indispensables sur cette
même révision. Pour une attente externe, exiger un événement de reprise lié
à l’attente et vérifier la levée de celle-ci. Le signal déclenche un contrôle
des prérequis par le coordinateur. Il ne vaut ni attestation ni accord humain.

Le registre SQLite du poste réserve chaque attente une seule fois. L’agent
planifié relit les conditions, lance la procédure locale de la story pour les
réservations valides et consigne une issue. Une interruption après réservation
exige un rapprochement avec les missions et les preuves avant toute suite.
Les textes libres et les chemins du cockpit ne deviennent jamais des commandes.
Une suspension de la planification laisse le registre intact.
