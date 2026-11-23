 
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
6. **Fin du programme** : fermeture de la connexion X11 et arrêt du processus.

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
	gcc gel_all.c -o gel_all -lX11
	./gel_all
```

```python
python3 gel_all.py
```

Après lancement du programme : 
- **Ctrl + L** -> Defreeze clavier/souris et verrouille la session.

### Sécurité

- Si la capture du clavier ou de la souris échoue, le programme s'arrête en libérant les ressources nécessaires.
- Si la commande de verrouillage spécifique à l'environnement échoue, le programme essaie `xdg-screensaver lock`, puis `loginctl lock-session`.
- Version **C** : les commandes sont exécutées avec fork() et execvp(), sans shell.
- Version **Python** : les commandes sont exécutées avec subprocess.run(), sans shell.
- Les ressources X11 sont libérées lors de la sortie normale.


### A faire

- Compatibilité Wayland native : non prise en charge.
  Nécessite une approche différente selon le compositeur Wayland.
- Supprimer Echap + alarm(30) -> FAIT
- Lancement automatique au démarrage. -> FAIT (avec un shorcut personnalisé selon le user)
- Améliorer la robustesse du fonctionnement en arrière-plan sans empêcher l'arrêt légitime du programme. EN COURS

### Objectif

L'objectif est de démontrer la **capture des périphériques d'entrée sous X11**, la gestion des événements clavier et le verrouillage d'une session Linux selon l'environnement de bureau utilisé.


## Tests de sécurité - `gel_all` (C et Python)

### Préparation (une seule fois)

```bash
sudo apt install -y libx11-dev xdotool xinput
gcc gel_all.c -o gel_all -lX11
```

> ⚠️ **Astuce importante :** une fois `gel_all` lancé, le clavier est bloqué, on ne peut plus taper de commande.
> On écrit donc la commande de test **avant**, avec un délai (`sleep 5`), puis on lance `./gel_all` sur la même ligne.
> Pour tester la version Python, remplacer `./gel_all` par `python3 gel_all.py` et `pgrep -x gel_all` par `pgrep -f gel_all.py`.

Pour chaque test : faire une **capture d'écran** du terminal et noter **Réussi / Échoué**.

### Tableau récapitulatif

> "Réussi" = le test a été exécuté et le résultat attendu a été observé. "Non" = le résultat attendu n'a pas été observé. À remplir après avoir fait les tests.

| N° | Test | Statut (Réussi / Non) |
|----|------|-----------------------|
| 1 | Tuer avec `kill -9` | |
| 2 | Tuer avec un signal normal (TERM, HUP, INT) | |
| 3 | Changer de console texte (`Ctrl+Alt+F3`) | |
| 4 | Faux `Ctrl+L` envoyé par un autre programme | |
| 5 | Brancher un 2ᵉ clavier et une 2ᵉ souris USB | |
| 6 | Course de vitesse après `Ctrl+L` | |
| 7 | Échec de la commande de verrouillage | |
| 8 | Tentative d'injection de commande | |
| 9 | Disposition clavier sans la lettre « l » | |
| 10 | Espionner les frappes pendant le blocage | |
| 11 | Droits du lancement automatique au démarrage | |
| Bonus | Prouver l'absence de shell (`strace`) | |

---

### 1. Tuer le programme avec `kill -9`

**À faire :**
```bash
(sleep 5; kill -9 $(pgrep -x gel_all)) & ./gel_all
```
**Attendu :** après 5 s, le clavier et la souris repartent, **mais l'écran ne se verrouille pas**.
**Ça prouve :** n'importe qui peut annuler le blocage sans verrouillage → **faille**.

### 2. Tuer le programme avec un signal normal

**À faire (un essai par signal, en C puis en Python) :**
```bash
(sleep 5; kill -TERM $(pgrep -x gel_all)) & ./gel_all
(sleep 5; kill -HUP  $(pgrep -x gel_all)) & ./gel_all
(sleep 5; kill -INT  $(pgrep -x gel_all)) & ./gel_all
```
**Attendu :** même résultat que le test 1, pas de verrouillage.
**Ça prouve :** le programme ne protège contre aucun signal, même les plus simples → **faille corrigible**.

### 3. Changer de console texte

**À faire :** lancer `./gel_all`, puis appuyer sur `Ctrl+Alt+F3`. Pour revenir : `Ctrl+Alt+F1`, `F2` ou `F7` (selon la machine).
**Attendu :** on arrive sur une console texte, hors du blocage.
**Ça prouve :** le blocage ne couvre que X11, pas tout le système → **limite non corrigible par le programme**.

### 4. Faux `Ctrl+L` envoyé par un autre programme

**À faire :**
```bash
(sleep 5; DISPLAY=:0 xdotool key ctrl+l) & ./gel_all
```
**Attendu :** le programme se déclenche tout seul, comme si quelqu'un avait appuyé sur les touches.
**Ça prouve :** le programme ne distingue pas un vrai clavier d'un clavier simulé → **limite de X11**.

### 5. Brancher un 2ᵉ clavier et une 2ᵉ souris USB

**À faire :** lancer `./gel_all`, puis brancher un clavier et une souris USB supplémentaires et essayer de les utiliser.
**Attendu :** tout reste bloqué.
**Ça prouve :** le blocage couvre aussi les périphériques branchés après coup → **point positif** (si un périphérique passe : **faille**).

### 6. Course de vitesse après `Ctrl+L`

**À faire :**
```bash
(sleep 5; xdotool key ctrl+l; sleep 0.05; xdotool mousemove 500 500 click 1) & ./gel_all
```
**Attendu :** observer (idéalement en vidéo) si le curseur bouge avant que l'écran soit verrouillé.
**Ça prouve :** s'il existe un court moment où tout est libre mais pas encore verrouillé.

### 7. La commande de verrouillage échoue

**À faire :**
```bash
PATH=/nonexistent ./gel_all
```
Puis appuyer sur `Ctrl+L`.
**Attendu :** message « Aucune commande de verrouillage n'a reussi », clavier libéré, session **non** verrouillée.
**Ça prouve :** en cas d'échec, le programme laisse tout ouvert → **faille de conception**.

### 8. Tentative d'injection de commande

**À faire :**
```bash
XDG_CURRENT_DESKTOP='gnome; touch /tmp/preuve' ./gel_all
```
Puis `Ctrl+L`, puis :
```bash
ls /tmp/preuve
```
**Attendu :** "No such file or directory" : le fichier n'existe pas.
**Ça prouve :** aucune injection possible (pas de shell dans le code) → **point positif à mettre en avant**.

### 9. Disposition clavier sans la lettre "l"

**À faire :** noter d'abord votre disposition avec `setxkbmap -query`, puis :
```bash
(sleep 15; pkill -x gel_all; setxkbmap -layout fr) & setxkbmap -layout ru; ./gel_all
```
(remplacer `fr` par votre disposition). Pendant les 15 s, essayer `Ctrl+L`.
**Attendu à vérifier :** `Ctrl+L` ne fait rien, le clavier reste bloqué jusqu'à l'arrêt automatique.
**Ça prouve :** risque de rester bloqué pour toujours avec certaines dispositions → **faille de disponibilité**.

### 10. Espionner les frappes pendant le blocage

**À faire :**
```bash
xinput test-xi2 --root > /tmp/frappes.txt & XI=$!
./gel_all
```
Taper quelques lettres, puis `Ctrl+L`, puis :
```bash
kill $XI; grep -c RawKeyPress /tmp/frappes.txt
```
**Attendu à vérifier :** un nombre supérieur à 0 → les frappes ont été vues par un autre programme.
**Ça prouve :** le blocage n'empêche pas un espion (keylogger) → **limite**.

---

### 11. Droits du lancement automatique au démarrage

**À faire (dans le dossier du projet) :**
```bash
ls -l gel_all gel_all.py
ls -l ~/.config/autostart/
grep -i "exec" ~/.config/autostart/*.desktop
find . ~/.config/autostart -maxdepth 1 -perm -o+w
```
(Si le démarrage automatique est configuré ailleurs, adapter le dossier ; la 3ᵉ commande montre quel fichier est lancé.)
**Attendu :** les fichiers appartiennent à votre utilisateur, sans droit d'écriture pour les autres (pas de `rwxrwxrwx`), et la dernière commande n'affiche **rien**.
**Ça prouve :** personne d'autre ne peut remplacer le programme lancé au démarrage → **point positif** (si un fichier s'affiche : **faille**, corriger avec `chmod go-w <fichier>`).

---

### Bonus : prouver qu'il n'y a pas de shell

```bash
strace -f -e trace=execve ./gel_all
```
Appuyer sur `Ctrl+L` : la trace montre la commande exacte lancée, sans `/bin/sh`.

---

### Conclusion 

| Type | Tests | Que faire |
|---|---|---|
| **Failles corrigibles** | 1 (en partie), 2, 7 | Intercepter `SIGTERM`/`SIGHUP`/`SIGINT` et verrouiller avant de quitter ; verrouiller même si la commande échoue |
| **Limites assumées** | 1 (`kill -9`), 3, 4, 10 | Impossibles à corriger dans le programme seul, à documenter |
| **Points positifs** | 5, 8 | À valoriser |
| **À vérifier** | 6, 9, 11 | Selon ce que vous observez |

Après correction, **refaire les tests 1 et 2** et présenter "avant / après".
