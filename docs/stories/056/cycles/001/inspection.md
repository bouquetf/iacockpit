# Collecte JetBrains du 23 décembre

Connecteur get_file_problems, projectPath et chemins absolus du worktree 056, errorsOnly=false. SHA-256 identiques avant et après lecture. Aucune erreur ni alerte renvoyée.

| Fichier | SHA-256 |
| --- | --- |
| tools/diagnostics.py | D9CD7891DFF5D122237554CF7B26FAB16AF289AA32FD23F3EC77899EB185B53E |
| tools/test_diagnostics.py | 256E51A9AA507C131C8C5831B7991A803B179394F2CCC70D01B90DEBDBE3A37C |
| .agents/skills/story-loop-fr/scripts/cycle.py | 20AA27511521EC045D8BA2F325D2F6677A2BFE12D928FE23D0BC956457CF24BE |
| .agents/skills/story-loop-fr/scripts/test_cycle.py | DD1363D49661817E1B3211300C643C63AF7D1E61E6813384878168D71A5F05A7 |

**Preuve partielle.** La résolution relative du fichier propre à 056 (conception.md) échoue, la lecture absolue réussit. Le projet actif ne peut donc pas être assimilé au worktree. Le SDK temurin-25 et Project Default sont configurés sur disque. Le profil actif, l’indexation et les plugins restent à attester par une inspection du projet 056. Ne pas lancer une seconde inspection CLI sur une instance utilisateur en service.

## Nouvelle collecte après reprise r0

Mêmes paramètres et limites, quatre réponses sans diagnostic, empreintes stables avant et après lecture. Ces valeurs remplacent le tableau initial pour la revue finale.

| Fichier | SHA-256 |
| --- | --- |
| tools/diagnostics.py | D8FE716E68722798A4B2F6DF96A027EE81AF68A8D3B4E554A8ABE54EE3505F5C |
| tools/test_diagnostics.py | 7FF555B455CB2CBC1BA457B06BADF01B1017C1DA2029DEFF2C982604563CB94E |
| .agents/skills/story-loop-fr/scripts/cycle.py | 58997898A32D1F10CD4B04C463421E3F1508EC7170BF3D62765CFAB2C45BDBE4 |
| .agents/skills/story-loop-fr/scripts/test_cycle.py | E8C1F18C925C896A93232E07DD3514E09D80BBD6F2A782F021AB99E6BC695FF3 |
