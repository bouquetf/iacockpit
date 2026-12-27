# B04 — trois essais différentiels du 25 décembre

Sur une copie jetable de 97325e7, construire une racine synthétique et deux pointes divergentes, sans hook. Pour chaque paire, extraire l’inventaire complet de la cible et de la combinaison par `ci.snapshot.candidate` et `ci.review.inventory`. Contrôler les identifiants de blobs des fichiers analysés. Jenkins jetable pipeline 027, job main, sans navigateur, trois exécutions en série entre 08h58 et 09h12. Le processus du courtier a été lancé avant la dernière correction d’affichage des exceptions. Relecture par `verified_passes`, deux parents et SHA calculé identiques, inventaires vérifiés une seconde fois, nettoyage et sortie 0.

| Build | Comparaison ciblée | Résultat observé |
|---|---|---|
| 1 | IntelliJ IDEA Ultimate 263.9005.84, Project Default, temurin-25 | Une alerte JS inchangée sur cible, source seule et combinaison. Nouvelle alerte faible PyShadowingNamesInspection sur la seule combinaison, ligne 9. Régression. |
| 2 | ESLint 10.17.0, même chemin de règles | Une alerte no-unused-vars déplacée, sévérité inchangée. Aucune régression. |
| 3 | ESLint 10.17.0, même configuration | Le déplacement vers le sous-répertoire strict fait passer l’alerte de warning à error. Régression. |

### Méthode de reproduction

- Dans `signals/probe.py`, une fonction compute double son paramètre value. La cible ajoute une globale probe_value et la source renomme le paramètre en probe_value. Export XML par `inspect.bat <copie> <copie>/.idea/inspectionProfiles/Project_Default.xml <sortie> -d <copie>/signals -v2` sur trois répertoires isolés. Relever chemin relatif, identifiant de règle, élément surligné et son SHA-256, niveau.
- Dans `signals/legacy/example.js`, une seule ligne `const unusedValue = 27;` terminée par LF. Déplacer sans modification en legacy/moved.js puis dans une expérience distincte en strict/moved.js. Export avec `node eslint.js --no-inline-config --config <profil> --format json --output-file <sortie> signals`, sorties 0, 0 et 1. Profil expérimental commun appliquant no-unused-vars en warn pour signals/**/*.js puis en error pour signals/strict/**/*.js. Relever chemin, règle, symbole, SHA-256 du contenu et niveau.
- Appliquer `ci.review.moves`, `tools.diagnostics.check_unresolved_moves` et `classify` sur les groupes de diagnostics. Dans les relevés ci-dessous, result qualifie uniquement ces classes. Les trois constructions Jenkins sont vertes. Les alertes proviennent d’exports externes sur le sous-ensemble signals. Ces essais ne mesurent ni la couverture complète #056 ni une décision de promotion. Aucun rapport complet ni consentement simulé.

### Relevés sur la phase combined

```json
[
  {
    "test": "weak",
    "attempt": "249c3fd7509647a78c9d8580d99c1f8a",
    "build": 1,
    "tested": "8897ab84541768a5dcfadd5840c331908b0c4a2f",
    "parents": [
      "b01c2ab2f29e96d3aa4870029608fabc4b6048f6",
      "3a3b7d2a33200a6d24d227da86e0d88ba078ba26"
    ],
    "manifest": "818c3caa99e38ee6887f2682ca4cd50ac3bbd0da6ef409abd28b3061b6f1cabc",
    "package": "630c411f5a3fd1e0f5e4e3438b1de5277708c3aeccba03050c68442519875d7a",
    "diagnostics": {
      "reference": "c444995bf717e12a80fad4ec47152e21cb044b17c1cf3ab2b6564d045fd56908",
      "tested": "731bce9a5adf23af8bb5edf5a1990dad254451e26c545b19a7c8e2d9466c5da3",
      "tool": "IU-263.9005.84",
      "profile": "a8c3a0f7054049e799af13d895c5bce8be7562489f4be00a258a91726a2b81bd",
      "classes": {
        "unchanged": [
          {
            "id": "f1408433b7719a8a98f1203fb99df6657777f18c52cab72adee7c7eab952fbc6",
            "severity": "warning"
          }
        ],
        "resolved": [],
        "improved": [],
        "new": [
          {
            "id": "ecc5d88504d40e18c13187eeb5a1616df264b477a68f3f0638311f9b363aa3c1",
            "severity": "weak"
          }
        ],
        "worsened": []
      },
      "result": "FAIL"
    }
  },
  {
    "test": "move",
    "attempt": "27b604a0f5e34cbe95f289dbbe927e74",
    "build": 2,
    "tested": "8e1bd26d7e0f1c417434621a0c7acab71d330eaa",
    "parents": [
      "b01c2ab2f29e96d3aa4870029608fabc4b6048f6",
      "ba4235b9c8a33304a1048b7c5eea818dca4f1495"
    ],
    "manifest": "31b5c732f08e85cef329d03de6ca65d8ceb50ec88ffcd3e7284a8ff2f2393295",
    "package": "6881bddfe60f7da56c0be8ae36e036b7a6b62ed8e99cd26e31225f598646a37c",
    "diagnostics": {
      "reference": "c444995bf717e12a80fad4ec47152e21cb044b17c1cf3ab2b6564d045fd56908",
      "tested": "5edca302d7d87bc041fa8dbd3e5a7a668905a3975d99b1b23562f9eb7709c170",
      "tool": "eslint 10.17.0",
      "profile": "73442a39dc5d02df9208268202f8996c0e9340dcc39d2c8e19d68c9541aa2d64",
      "classes": {
        "unchanged": [
          {
            "id": "49165762461497bd57c6dcfd4ef95bfff84f74d07df8789c429e8dff69e09579",
            "severity": "warning"
          }
        ],
        "resolved": [],
        "improved": [],
        "new": [],
        "worsened": []
      },
      "result": "PASS"
    }
  },
  {
    "test": "worse",
    "attempt": "abbf035e3c0e45d49cd3f87ed20914a8",
    "build": 3,
    "tested": "1dd97451552c753b506207e9c8fcb7b338ebb354",
    "parents": [
      "b01c2ab2f29e96d3aa4870029608fabc4b6048f6",
      "46216eb5357abaa59f442b73cb29b42b2c5f2848"
    ],
    "manifest": "911ce73f035a25d5ed085aad1d078f95ace657a00623ef52934e8f92167ab9d7",
    "package": "3ec2df3b37b36981d7fa6b7d817e5cd440fe10c75809b98d8cdfd8dcfd8e6324",
    "diagnostics": {
      "reference": "c444995bf717e12a80fad4ec47152e21cb044b17c1cf3ab2b6564d045fd56908",
      "tested": "caeaf2d55169096c15da6970698541a7ed83104e0519663e614e71bb2041293c",
      "tool": "eslint 10.17.0",
      "profile": "73442a39dc5d02df9208268202f8996c0e9340dcc39d2c8e19d68c9541aa2d64",
      "classes": {
        "unchanged": [],
        "resolved": [],
        "improved": [],
        "new": [],
        "worsened": [
          {
            "id": "247b6d2742055dfae121cfd8ae2dd3271d18095dec2450819bbe37b48f547c8e",
            "previous": "warning",
            "severity": "error"
          }
        ]
      },
      "result": "FAIL"
    }
  }
]
```

```text
agent2 249c3fd7509647a78c9d8580d99c1f8a quick PASS 49965 verified
agent2 249c3fd7509647a78c9d8580d99c1f8a java PASS 28953 verified
agent2 249c3fd7509647a78c9d8580d99c1f8a web PASS 3791 verified
agent2 249c3fd7509647a78c9d8580d99c1f8a contract PASS 13988 verified
agent2 249c3fd7509647a78c9d8580d99c1f8a build PASS 8109 verified
agent2 249c3fd7509647a78c9d8580d99c1f8a package PASS 4006 verified
agent2 249c3fd7509647a78c9d8580d99c1f8a combined-quick PASS 49033 verified
agent2 249c3fd7509647a78c9d8580d99c1f8a combined-java PASS 30899 verified
agent2 249c3fd7509647a78c9d8580d99c1f8a combined-web PASS 3988 verified
agent2 249c3fd7509647a78c9d8580d99c1f8a combined-contract PASS 14192 verified
agent2 249c3fd7509647a78c9d8580d99c1f8a combined-build PASS 8232 verified
agent2 249c3fd7509647a78c9d8580d99c1f8a combined-package PASS 4259 verified
Batch complete: 1 attempts in 269.6s
agent2 27b604a0f5e34cbe95f289dbbe927e74 quick PASS 49958 verified
agent2 27b604a0f5e34cbe95f289dbbe927e74 java PASS 28787 verified
agent2 27b604a0f5e34cbe95f289dbbe927e74 web PASS 3979 verified
agent2 27b604a0f5e34cbe95f289dbbe927e74 contract PASS 14161 verified
agent2 27b604a0f5e34cbe95f289dbbe927e74 build PASS 8297 verified
agent2 27b604a0f5e34cbe95f289dbbe927e74 package PASS 4435 verified
agent2 27b604a0f5e34cbe95f289dbbe927e74 combined-quick PASS 50261 verified
agent2 27b604a0f5e34cbe95f289dbbe927e74 combined-java PASS 29072 verified
agent2 27b604a0f5e34cbe95f289dbbe927e74 combined-web PASS 3943 verified
agent2 27b604a0f5e34cbe95f289dbbe927e74 combined-contract PASS 14139 verified
agent2 27b604a0f5e34cbe95f289dbbe927e74 combined-build PASS 8275 verified
agent2 27b604a0f5e34cbe95f289dbbe927e74 combined-package PASS 4227 verified
Batch complete: 1 attempts in 260.6s
agent2 abbf035e3c0e45d49cd3f87ed20914a8 quick PASS 49805 verified
agent2 abbf035e3c0e45d49cd3f87ed20914a8 java PASS 29125 verified
agent2 abbf035e3c0e45d49cd3f87ed20914a8 web PASS 3874 verified
agent2 abbf035e3c0e45d49cd3f87ed20914a8 contract PASS 14139 verified
agent2 abbf035e3c0e45d49cd3f87ed20914a8 build PASS 8171 verified
agent2 abbf035e3c0e45d49cd3f87ed20914a8 package PASS 4283 verified
agent2 abbf035e3c0e45d49cd3f87ed20914a8 combined-quick PASS 49998 verified
agent2 abbf035e3c0e45d49cd3f87ed20914a8 combined-java PASS 29029 verified
agent2 abbf035e3c0e45d49cd3f87ed20914a8 combined-web PASS 3937 verified
agent2 abbf035e3c0e45d49cd3f87ed20914a8 combined-contract PASS 14158 verified
agent2 abbf035e3c0e45d49cd3f87ed20914a8 combined-build PASS 8216 verified
agent2 abbf035e3c0e45d49cd3f87ed20914a8 combined-package PASS 4552 verified
Batch complete: 1 attempts in 262.3s
```
