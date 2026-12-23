# Tâche 057 — ouverte

Après resélection par l’utilisateur, contrôle complet à la volée sur les chemins définitifs des 24 exemples. Aucune erreur, aucun avertissement et aucun délai dépassé, voir build/validation/ide017/httpfinal.json. `.\gradlew.bat build --warning-mode all` sur Java 21 code 0, 98 tests réussis, Checkstyle réussi. L’export de lot de 23 h 47 reste antérieur à la dernière sélection et contient neuf avertissements HTTP. Il ne prouve pas encore la conformité globale.

Sur a9341fc, http17 (fix_outillage), httprev17 (qa_statique). Création autorisée de docs/stories/001/story/http-client.env.json. SHA-256 19952d6aa0e835284bf7045ccd1420387c1ea568ff4d74a6f4f1cc25babb0eb0. 24 profils, 104 entrées synthétiques, aucune sortie de réponse préremplie. Les profils 002 et 003 sont vides. Les URL en dur de ces exemples sont conservées. Aucune requête, aucun réglage personnel modifié. `python -B build/validation/env014/verify.py` et `python -B build/validation/env017/check.py` codes 0, 128 empreintes vérifiées. Témoins sur copies identiques, 264 puis 0, 49 après retrait de baseUrl puis 0. Revue favorable. Voir [suivi](suivi.md).

Le contrôle de lot de 23 h 47 et le contrôle ciblé sur les 24 exemples confirment 9 alertes sur 017 avant les renommages. Le seuil brut est manqué. Voir les [preuves de cycle](suivi.md).
