# Story #062 : Suivre en direct les stories et le projet

**Lot :** Pilotage projet

## Description

Afficher dans le cockpit les écarts entre le plan initial et les progrès réels du projet et de chaque story.

## Critères d'acceptation

- [ ] Sur le projet IA Cockpit, retrouver depuis une story la révision et les preuves autorisées. Si une URL de test existe, la rattacher à la tentative correspondante. Signaler une URL absente ou périmée sans la présenter comme un essai disponible. La consultation ne déclenche ni fusion ni promotion personnelle.

- [ ] Conserver une référence datée du périmètre, des critères, des dépendances et des jalons prévus. Distinguer ajouts, reports et retraits sans réécrire la référence.
- [ ] Depuis la vue projet, ouvrir une story et retrouver cycle, tâches prévues et terminées, contrôles, blocages, verdict, décision attendue, livraison et liens de preuve. Distinguer terminé, validé et intégré.
- [ ] Actualiser les deux vues sans rechargement à partir des plans, reçus, audits et événements Git ou CI. Afficher source, dernière synchronisation et état périmé. Reprendre après coupure par resynchronisation sans doublons.
- [ ] Afficher les dénominateurs et les données manquantes. Ne pas inventer de délai. Signaler les dépendances bloquées et permettre de comprendre le prochain choix sans déclencher de livraison.
- [ ] Respecter les droits du projet, masquer les secrets, conserver le focus clavier et annoncer les transitions importantes sans répétition.

## Tests automatisés

- Test d’intégration : simuler deux tentatives successives, puis une URL expirée. Vérifier que la vue ne rattache jamais un ancien essai à la nouvelle révision.

- Rejouer deux stories dont une bloquée, une modification du plan, un GO non intégré et une fusion. Vérifier les agrégats, le délai de mise à jour fixé avant réalisation, les événements hors ordre, la reconnexion, les droits et le clavier.

## Documentation

Décrire les sources, les calculs, la fréquence de secours et la lecture des écarts.

## Valeur utilisateur

Savoir ce qui avance, ce qui bloque et quelle décision prendre sans consulter plusieurs journaux.

## Dépendances

- [Story #032](../../../032-done/story.md)
