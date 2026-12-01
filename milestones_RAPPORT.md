# Rapport des milestones — Transparent Lock Screen for Linux

L'objectif du projet est de bloquer temporairement le clavier et la souris tout en laissant le bureau visible, puis de verrouiller la session Linux avec Ctrl + L.

## M1 — Recherche et expérimentation (semaine 4)

### **Objectif** : identifier une solution technique adaptée à Linux.

- Suppression du timer et expérimentation du masquage du curseur.
- Recherches sur SDL.
- **Résultat :** simplification du fonctionnement et exploration des solutions techniques.
- **Pomodoro :** 4 prévus, 3 réalisés.

## M2 — Prototype fonctionnel (semaine 6)

### **Objectif**: obtenir un premier prototype fonctionnel sans droits administrateur.
- Développement du blocage et du déblocage avec Ctrl + L sous X11, sans sudo.
- Détection de l'environnement graphique et choix de la commande de verrouillage.
- **Résultat :** prototype fonctionnel sur une machine Linux physique.
- **Pomodoro :** 10 prévus, 10 réalisés.

## M3 — Fiabilisation et tests (semaines 7 à 9)

### **Objectif** : améliorer la stabilité et la fiabilité du programme.
- Suppression d'Échap et de `alarm(30)`.
- Amélioration du fonctionnement en arrière-plan et ajout de journaux de débogage.
- Tests répétés sous Linux Mint Cinnamon et recherches sur le lancement automatique.
- **Résultat :** amélioration de la stabilité du programme.
- **Pomodoro :** 40 prévus, 31 réalisés.

## M4 — Finalisation des versions C et Python (semaine 10)

### **Objectif** : adapter le programme aux dernières demandes du client.

- Blocage immédiat des périphériques dès le lancement.
- Développement d'une version Python à la demande du client.
- Étude des limitations de Wayland.
- **Résultat :** version 1.0 en C et Python sous X11.
- **Pomodoro :** 15 prévus, 8 réalisés.

## M5 — Validation finale (semaine 11)

### **Objectif** : vérifier que le programme répond aux attentes du client.

- Tests sur Debian XFCE et Kali Linux, y compris avec des périphériques externes.
- Rédaction du README et démonstration au professeur.
- **Résultat :** fonctionnement accepté par le professeur (oralement), informé de la limitation concernant Wayland.
- **Pomodoro :** 8 prévus, 4 réalisés.

## Difficultés rencontrées et décisions prises

- **Permissions** : recherche d'une solution fonctionnant sans droits administrateur (sudo).

- **Wayland** : impossibilité de mettre en place le fonctionnement souhaité dans les contraintes du projet. Limitation communiquée au client.

- **Compatibilité** : adaptation des commandes de verrouillage selon l'environnement graphique.

- **Gestion du temps** : les installations et les tests sur plusieurs distributions Linux ont nécessité davantage de temps que prévu.

- **Évolution des besoins** : adaptation du fonctionnement et création d'une version Python à la demande du client.

| Milestone          | Prévus | Réalisés | Écart |
|--------------------|-------:|---------:|------:|
| M1                 | 4      | 3        | -1    |
| M2                 | 10     | 10       | 0     |
| M3                 | 40     | 31       | -9    |
| M4                 | 15     | 8        | -7    |
| M5                 | 8    | 4      | -4   |
| Semaine 5 (maladie)| 6      | 0        | -6    |
| **Total**          | **83** | **56**   | **-27** |

Durée d'un Pomodoro : 25 minutes.

- **Temps prévu :** 34 h 30.
- **Temps réalisé :** 23 h 20.
- **Écart :** 11 h 15.

## Changelog

| Période | Modifications |
|---|---|
| Semaine 4 | Suppression du timer et expérimentation du masquage du curseur. |
| Semaine 6 | Fonctionnement sans sudo, ajout de Ctrl + L et détection de l'environnement graphique. |
| Semaine 7 à 9 | Suppression d'Échap et d'alarm(30), amélioration de la stabilité et ajout de journaux de débogage. |
| Semaine 10 | Blocage immédiat au lancement et développement de la version Python. |
| Semaine 11 | Tests finaux, documentation et validation par le client. |

## User Stories

- En tant qu'utilisateur, je veux bloquer mon clavier et ma souris tout en laissant mon écran visible.
- En tant qu'utilisateur, je veux utiliser Ctrl + L (modifiable) pour libérer les périphériques et verrouiller ma session.
- En tant qu'utilisateur, je veux pouvoir exécuter le programme sans droits administrateur.
- En tant qu'utilisateur, je veux pouvoir modifier le raccourci clavier.
- En tant qu'utilisateur, je veux pouvoir utiliser le programme sur différents environnements graphiques sous X11.
- En tant que client, je veux disposer d'une version en C.

## Use Cases

| ID | Cas d'utilisation | Résultat attendu |
|---|---|---|
| UC01 | Lancer le programme | Blocage immédiat du clavier et de la souris. |
| UC02 | Appuyer sur Ctrl + L (modifiable) | Libération des périphériques et demande de verrouillage de la session. |
| UC03 | Connecter un clavier externe pendant le blocage | Le blocage reste actif. |
| UC04 | Exécuter le programme sans sudo | Fonctionnement normal sous X11. |
| UC05 | Modifier le raccourci dans le code | Utilisation du nouveau raccourci. |
| UC06 | Échec de la capture des périphériques | Libération des ressources et arrêt du programme. |

flowchart TD
    A[Lancement du programme] --> B[Connexion à X11]
    B --> C[Capture du clavier et de la souris]
    C --> D{Capture réussie ?}
    D -->|Non| E[Libération des ressources]
    E --> K[Fin du programme]
    D -->|Oui| F[Périphériques bloqués]
    F --> G{Ctrl + L détecté ?}
    G -->|Non| F
    G -->|Oui| H[Attente du relâchement de L]
    H --> I[Libération des périphériques]
    I --> J[Demande de verrouillage de la session]
    J --> K
	
## PDCA

### Plan — Planifier
- Analyser les besoins du client.
- Rechercher les solutions techniques sous Linux.
- Prévoir les tâches et les Pomodoro nécessaires.

### Do — Réaliser
- Développer un prototype en C sous X11.
- Implémenter le blocage des périphériques et le verrouillage.
- Développer une version Python.

### Check — Vérifier
- Tester sur plusieurs distributions Linux.
- Vérifier le fonctionnement avec des périphériques externes.
- Identifier les limitations concernant Wayland.
- Comparer les Pomodoro prévus et réalisés.
- Présenter le programme au client.

### Act — Améliorer
- Corriger les dysfonctionnements identifiés.
- Simplifier le fonctionnement du programme.
- Adapter le programme aux demandes du client.
- Documenter les limitations techniques.
- Finaliser la version 1.0	