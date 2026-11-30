# GlassLock
 
GlassLock bloque temporairement le clavier et la souris, puis demande le verrouillage de la session Linux. Il existe en C et en Python.

Pour comprendre la sécurité du projet, commencer par [le dossier SDL](SDL.md). Il explique simplement les risques, les corrections et les limites.

## Description du programme

Ce projet propose deux implémentations, en C et en Python, permettant de bloquer temporairement les entrées du clavier et de la souris sous Linux avec X11.

Dès l'exécution du programme, les périphériques sont bloqués. L'utilisateur peut ensuite utiliser Ctrl + L pour libérer les périphériques et déclencher le verrouillage de la session Linux. Le programme se termine après cette opération.

Les deux versions nécessitent une session X11 et ne prennent pas en charge Wayland nativement.

### Fonctionnement

1. **Initialisation** : connexion à X11 et récupération de la fenêtre racine.
2. **Gestion des répétitions** : utilisation de **XkbSetDetectableAutoRepeat()** pour éviter les déclenchements liés à la répétition d'une touche.
3. **Blocage immédiat** : capture de la souris avec **XGrabPointer()** en mode synchrone, puis du clavier avec **XGrabKeyboard()**.
4. **Détection de Ctrl + L** : écoute des événements **KeyPress** et **KeyRelease**, avec vérification de **ControlMask**.
5. **Libération et verrouillage** : au relâchement de L, libération des périphériques avec **XUngrabKeyboard()** et **XUngrabPointer()**, puis appel à la fonction de verrouillage de session.
6. **Fin du programme** : fermeture de la connexion X11 et arrêt du processus. Une demande d'arrêt par `SIGTERM`, `SIGINT` ou `SIGHUP` pendant le blocage passe aussi par la libération des entrées et une demande de verrouillage.

### Modification du raccourci clavier

- Le raccourci par défaut est **Ctrl + L**, mais il peut être modifié directement dans le code :

	- En **C** : remplacer **XK_l** par la touche souhaitée (ex. XK_k pour Ctrl + K).

	- En **Python** : remplacer **ord("l")** par la touche souhaitée (ex. ord("k") pour Ctrl + K).

	- La touche **Ctrl** est définie par **ControlMask** en C et par la valeur 4 en Python. Pour conserver Ctrl et changer uniquement la lettre, il suffit de modifier XK_l ou ord("l").

### Compilation et exécution
Sous Linux, la bibliothèque de développement X11 est nécessaire:
```bash
	sudo apt update
	sudo apt install libx11-dev
```

Pour le programme : 
```bash
	gcc -std=c11 -Wall -Wextra gel_all.c -o gel_all -lX11
	./gel_all
```

```python
python3 gel_all.py
```

Après lancement du programme : 

- **Ctrl + L** -> libère le clavier et la souris, puis demande le verrouillage de la session.

### Sécurité

- Si la capture du clavier ou de la souris échoue, le programme s'arrête en libérant les ressources nécessaires.
- Si la commande de verrouillage spécifique à l'environnement échoue, le programme essaie `xdg-screensaver lock`, puis `loginctl lock-session`.
- Version **C** : les commandes sont exécutées avec fork() et execvp(), sans shell.
- Version **Python** : les commandes sont exécutées avec subprocess.run(), sans shell.
- Les ressources X11 sont libérées lors de la sortie normale.
- Les interruptions `SIGTERM`, `SIGINT` et `SIGHUP` pendant le blocage déclenchent également une demande de verrouillage, même sans nouvelle frappe.
- Si toutes les commandes de verrouillage échouent, un avertissement est affiché et le code de sortie est `1`.
- Après une demande acceptée, le code est `0` pour Ctrl + L, ou `128 + numéro du signal` pour une interruption (`143` pour TERM, `130` pour INT, `129` pour HUP).
- La touche L doit être disponible au démarrage, sinon le programme refuse le blocage.

**Limites :** `kill -9` ne peut pas être intercepté. Il reste un intervalle entre la libération des entrées et le verrouillage réel. Une commande qui accepte la demande ne prouve pas que l'écran est déjà verrouillé. GlassLock ne remplace pas le verrouilleur du système et ne protège pas contre un programme malveillant autorisé à accéder à X11.


### A faire

- Compatibilité Wayland native : non prise en charge.
  Nécessite une approche différente selon le compositeur Wayland.
- Supprimer Echap + alarm(30) -> FAIT
- Lancement automatique au démarrage. -> FAIT (avec un shorcut personnalisé selon le user)
- Gestion des interruptions normales et signalement des échecs de verrouillage : ajoutés et testés sur un écran X11 virtuel.
- Vérifier le verrouillage réel sur le bureau Linux utilisé : à faire avec le [guide de tests](TESTS_SECURITE.md).

### Objectif

L'objectif est de démontrer la **capture des périphériques d'entrée sous X11**, la gestion des événements clavier et le verrouillage d'une session Linux selon l'environnement de bureau utilisé.


## Tests de sécurité

Les tests détaillés et le tableau à remplir sur une vraie session Linux sont dans [TESTS_SECURITE.md](TESTS_SECURITE.md).

Pour exécuter les 28 tests automatisés sous Linux avec un écran X11 virtuel :

```bash
sudo apt install gcc libx11-dev python3 xvfb xdotool
python3 -m unittest discover -s tests -v
```

Ils vérifient les commandes et la libération des entrées. Le verrouillage visible et l'authentification doivent aussi être vérifiés sur le bureau Linux utilisé.
