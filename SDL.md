# Démarche de sécurité de GlassLock

GlassLock bloque temporairement le clavier et la souris sous Linux avec X11. Avec **Ctrl + L**, il libère les entrées et demande au système de verrouiller la session.

Le **SDL** (*Security Development Lifecycle*) consiste à intégrer la sécurité au développement : définir les besoins, chercher les risques, ajouter des protections et les tester. Cette démarche simplifiée s'inspire du [SDL de Microsoft](https://www.microsoft.com/en-us/securityengineering/sdl).

**L'amélioration principale : lorsqu'on demande l'arrêt de GlassLock pendant le blocage, il tente aussi de verrouiller la session.**

## 1 Ce que nous voulons protéger

Nous voulons éviter les actions involontaires sur le bureau et mieux gérer l'arrêt du programme. Le compte Linux, le serveur X11 et le verrouilleur du bureau sont supposés fonctionner normalement.

GlassLock ne remplace pas le verrouilleur Linux : celui-ci affiche l'écran de verrouillage et contrôle l'authentification. Un programme malveillant disposant du même compte ou d'un accès à X11 reste hors de la protection offerte par ce projet.

| Besoin | Règle retenue |
| --- | --- |
| Utiliser seulement les droits nécessaires | Lancer GlassLock avec son compte, sans `sudo`. |
| Éviter un blocage sans raccourci utilisable | Refuser le démarrage si la touche L n'est pas disponible. |
| Gérer un arrêt normal pendant le blocage | Traiter `SIGTERM`, `SIGINT` et `SIGHUP`, puis demander le verrouillage. |
| Signaler une erreur | Si toutes les commandes échouent, afficher un avertissement et terminer avec le code `1`. |
| Éviter l'exécution de texte comme une commande | Exécuter les commandes avec des arguments séparés, sans shell. |

## 2 Comment fonctionne la protection

```mermaid
flowchart TD
    A["Clavier et souris capturés par GlassLock"] --> B["Ctrl + L ou demande d'arrêt normal"]
    B --> C["Libération du clavier et de la souris"]
    C --> D["Demande de verrouillage au système Linux"]
    D --> E{"Commande acceptée ?"}
    E -->|Oui| F["Résultat affiché et fin du programme"]
    E -->|Non| G["Essai suivant ou signalement de l'échec"]
    G --> F
```

Les entrées sont libérées pour que le verrouilleur Linux puisse les récupérer. **Il reste donc un intervalle entre leur libération et le verrouillage effectif.** La correction ne supprime pas cette limite.

## 3 Les principaux risques

Les priorités indiquent ce qu'il faut traiter en premier dans ce projet.

| Risque | Priorité | Protection ou limite |
| --- | --- | --- |
| Le programme est interrompu pendant le blocage | Élevée | Il traite les trois signaux d'arrêt prévus et demande le verrouillage. |
| Aucune commande ne parvient à verrouiller | Élevée | Il essaie les solutions de repli, puis signale l'échec. La session peut rester accessible. |
| Une action passe avant le verrouillage effectif | Élevée | Intervalle connu, à observer sur une vraie session Linux. |
| Le processus reçoit `kill -9` ou plante brutalement | Élevée | Le verrouillage de secours n'est pas garanti. `SIGKILL` ne peut pas être intercepté. |
| Un autre programme utilise les possibilités de X11 | Élevée | GlassLock ne protège pas contre un programme malveillant autorisé à accéder à X11. |
| Une variable d'environnement contient du texte de commande | Moyenne | Ce texte n'est pas envoyé à un shell par GlassLock. Un test vérifie ce scénario. |
| Quelqu'un remplace le programme ou une commande de verrouillage | Élevée | Protéger les fichiers et utiliser un `PATH` contenant des dossiers de confiance. |

Une commande externe qui ne répond pas peut également retarder la fin du programme. Le code actuel ne fixe pas de délai maximal aux commandes de verrouillage.

## 4 Ce qui a été changé dans le code

Les versions [C](gel_all.c) et [Python](gel_all.py) suivent la même logique :

1. Le gestionnaire de signal note qu'un arrêt a été demandé.
2. La boucle vérifie cette demande même si aucune touche n'est pressée.
3. Le programme libère les ressources X11 et tente le verrouillage.
4. Il affiche le résultat et renvoie un code permettant de détecter un échec.

Le gestionnaire C ne lance pas directement le verrouillage : il se contente de modifier un indicateur. Cela évite d'appeler des fonctions inadaptées à l'intérieur d'un gestionnaire de signal, conformément aux [règles POSIX sur les signaux](https://man7.org/linux/man-pages/man7/signal-safety.7.html).

Les messages apparaissent dans le terminal. Les touches tapées ne sont pas enregistrées dans un journal.

## 5 Les preuves apportées par les tests

Le 23 novembre 2026, **28 tests automatisés ont réussi** sous Linux, avec un écran X11 virtuel et des commandes de verrouillage simulées : 14 scénarios pour chaque version.

| Scénario | Version initiale | Version corrigée |
| --- | --- | --- |
| `SIGTERM` ou `SIGHUP` pendant le blocage | Arrêt sans demande de verrouillage | Demande de verrouillage exécutée |
| `SIGINT` sans frappe supplémentaire | Pas de verrouillage ; la version Python reste en attente dans le test | Demande de verrouillage exécutée sans frappe |
| Toutes les commandes de verrouillage échouent | Code de sortie `0`, malgré l'échec | Avertissement explicite et code `1` |
| `kill -9` | Aucune demande de verrouillage | Limite inchangée et vérifiée |

Les trois signaux et l'échec total ont aussi été testés sur la version initiale du dépôt (`4993750`) : les huit vérifications, en C et en Python, ne satisfaisaient pas les nouveaux critères.

**Ces tests prouvent le déclenchement des commandes et la libération des entrées. Ils ne prouvent pas l'apparition de l'écran de verrouillage.** Cette dernière vérification reste à faire sur le bureau Linux utilisé pour la démonstration, avec le [guide de tests](TESTS_SECURITE.md).



