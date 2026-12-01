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

