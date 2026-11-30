# Rapport des milestones — Transparent Lock Screen for Linux

L'objectif du projet est de bloquer temporairement le clavier et la souris tout en laissant le bureau visible, puis de verrouiller la session Linux avec Ctrl + L.

## M1 — Recherche et expérimentation (semaine 4)
- Suppression du timer et expérimentation du masquage du curseur.
- Recherches sur SDL.
- **Résultat :** simplification du fonctionnement et exploration des solutions techniques.
- **Pomodoro :** 4 prévus, 3 réalisés.

## M2 — Prototype fonctionnel (semaine 6)
- Développement du blocage et du déblocage avec Ctrl + L sous X11, sans sudo.
- Détection de l'environnement graphique et choix de la commande de verrouillage.
- **Résultat :** prototype fonctionnel sur une machine Linux physique.
- **Pomodoro :** 10 prévus, 10 réalisés.

## M3 — Fiabilisation et tests (semaines 7 à 9)
- Suppression d'Échap et de `alarm(30)`.
- Amélioration du fonctionnement en arrière-plan et ajout de journaux de débogage.
- Tests répétés sous Linux Mint Cinnamon et recherches sur le lancement automatique.
- **Résultat :** amélioration de la stabilité du programme.
- **Pomodoro :** 40 prévus, 31 réalisés.

## M4 — Finalisation des versions C et Python (semaine 10)
- Blocage immédiat des périphériques dès le lancement.
- Développement d'une version Python à la demande du client.
- Étude des limitations de Wayland.
- **Résultat :** version 1.0 en C et Python sous X11.
- **Pomodoro :** 15 prévus, 8 réalisés.

## M5 — Validation finale
- Tests sur Debian XFCE et Kali Linux, y compris avec des périphériques externes.
- Rédaction du README et démonstration au professeur.
- **Résultat :** fonctionnement accepté par le professeur, informé de la limitation concernant Wayland.
- **Pomodoro :** non renseignés séparément.

## Bilan

La version finale répond aux fonctionnalités principales demandées. Le fonctionnement sous Wayland reste une limitation connue.

Les semaines 4 à 10 totalisent 75 Pomodoro prévus et 52 réalisés (21 h 40), en incluant la semaine 5 interrompue pour cause de maladie. Les semaines 1 à 3 ne sont pas renseignées.
