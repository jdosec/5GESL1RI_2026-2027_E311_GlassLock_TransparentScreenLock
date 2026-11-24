# Tests de sécurité de GlassLock

Les tests automatisés vérifient le comportement du programme sans verrouiller le bureau réel. Les essais manuels permettent ensuite de vérifier l'écran de verrouillage sur une machine Linux/X11.

## Tests automatisés

Depuis le dossier du projet, sous Debian ou Ubuntu :

```bash
sudo apt install gcc libx11-dev python3 xvfb xdotool
python3 -m unittest discover -s tests -v
```

Le script crée son propre écran X11 virtuel et compile la version C dans un dossier temporaire. Il remplace les commandes de verrouillage par de petits programmes de test qui enregistrent leur appel et retournent un résultat contrôlé. Aucun compte administrateur n'est nécessaire pour exécuter les tests.

Les 14 scénarios suivants sont exécutés en C et en Python :

| Scénario | Résultat vérifié |
| --- | --- |
| Absence de serveur X11 | Démarrage refusé avec le code `1`. |
| Commandes de verrouillage absentes | Erreur explicite et code `1`. |
| Ctrl + L | Libération des entrées et appel de la commande prévue. |
| Échec du verrouillage après un signal | Solutions de repli essayées et code `1`. |
| Échec de toutes les commandes | Avertissement explicite et code `1`. |
| L sans Ctrl | Blocage conservé, aucune demande de verrouillage. |
| Session déclarée Wayland | Démarrage refusé avec le code `1`. |
| Échec des premières commandes | Solutions de repli essayées dans le bon ordre. |
| Deux instances du programme | La seconde échoue et ne libère pas les entrées de la première. |
| SIGHUP sans frappe | Libération des entrées et demande de verrouillage. |
| SIGINT sans frappe | Libération des entrées et demande de verrouillage. |
| SIGKILL | Entrées libérées par la fermeture de la connexion ; aucun verrouillage de secours. |
| SIGTERM sans frappe | Libération des entrées et demande de verrouillage. |
| Texte de commande dans la variable du bureau | Le fichier de preuve d'injection n'est pas créé. |

Pour les scénarios qui démarrent le blocage, une autre connexion X11 vérifie que le clavier et la souris sont effectivement capturés, puis libérés à la fin.

**Résultat du 23 novembre 2026 : 28 tests réussis**, sous Ubuntu via WSL, avec Python 3.14.4 et GCC 15.2.0. La compilation C utilise `-std=c11 -Wall -Wextra -Werror`.

Pour comparer avec le code initial, huit de ces vérifications ont aussi été exécutées sur le commit `4993750` dans une copie temporaire : les trois signaux et l'échec total, pour chaque version. Résultat : sept échecs d'assertion et un délai dépassé pour `SIGINT` en Python. Ces huit scénarios passent dans la version corrigée.

## Tests manuels essentiels

Faire ces essais sur une machine ou une VM de test **Linux avec une session X11**. Le clavier et la souris seront temporairement bloqués. Prévoir un accès de secours, par exemple une autre console ou SSH.

Compiler une fois la version C :

```bash
gcc -std=c11 -Wall -Wextra gel_all.c -o gel_all -lX11
```

### 1 Vérifier le verrouillage habituel

```bash
./gel_all
```

Appuyer sur **Ctrl + L**. Vérifier visuellement que le bureau est verrouillé et que l'authentification habituelle est demandée pour revenir à la session.

Refaire avec `python3 gel_all.py`.

### 2 Vérifier un arrêt normal

Copier le bloc entier avant de lancer le test. La commande différée cible uniquement le processus créé par cet essai.

```bash
./gel_all &
pid=$!
(sleep 5; kill -TERM "$pid") &
wait "$pid"
printf 'Code de sortie : %s\n' "$?"
```

Ne pas toucher au clavier. Après environ cinq secondes, GlassLock doit demander le verrouillage. **Observer l'écran**, puis s'authentifier pour retrouver le terminal. Le code attendu est `143` si une commande a accepté la demande ; `1` si toutes ont échoué.

Refaire en remplaçant `-TERM` par `-INT`, puis par `-HUP`. Les codes attendus en cas de demande acceptée sont respectivement `130` et `129`.

Refaire avec `python3 gel_all.py &` à la place de `./gel_all &`.

### 3 Vérifier un échec du verrouillage

Ce test provoque volontairement une absence de commandes de verrouillage.

```bash
PATH=/nonexistent ./gel_all
printf 'Code de sortie : %s\n' "$?"
```

Appuyer sur Ctrl + L. Attendu : avertissement `ECHEC : la session peut rester accessible.` et code `1`. La session peut rester ouverte : c'est le risque que ce test démontre.

Pour Python, déterminer son chemin avant de modifier le `PATH` :

```bash
python_bin=$(command -v python3)
PATH=/nonexistent "$python_bin" gel_all.py
printf 'Code de sortie : %s\n' "$?"
```

### Tableau des résultats réels

Ne remplir les cases qu'après avoir observé le résultat sur le bureau testé.

| Essai | Version C | Version Python | Preuve ou remarque |
| --- | --- | --- | --- |
| Ctrl + L puis authentification exigée | À tester | À tester | |
| SIGTERM sans frappe puis verrouillage visible | À tester | À tester | |
| SIGINT sans frappe puis verrouillage visible | À tester | À tester | |
| SIGHUP sans frappe puis verrouillage visible | À tester | À tester | |
| Échec des commandes signalé avec le code 1 | À tester | À tester | |

Noter la distribution, le bureau, le type de session et la date. Conserver une capture du terminal et, pour le verrouillage réel, une courte vidéo ou une photo de l'écran.

## Essais complémentaires et limites

Ces essais reprennent les autres risques étudiés dans le projet. Ils complètent les trois vérifications essentielles.

| Essai | Méthode | Observation à noter |
| --- | --- | --- |
| Arrêt brutal | Reprendre le test différé avec `kill -KILL "$pid"`. | Aucun verrouillage de secours attendu ; limite connue. |
| Changement de console | Pendant le blocage, essayer Ctrl + Alt + F3. | Le blocage X11 ne protège pas les autres consoles. Leur accès dépend de Linux. |
| Raccourci simulé | Programmer `xdotool key ctrl+l` avant le lancement. | Un programme autorisé à accéder à X11 peut déclencher la demande. Cela ne déverrouille pas une session déjà verrouillée. |
| Nouveau clavier ou nouvelle souris | Brancher un périphérique USB pendant le blocage. | Vérifier si ses entrées sont également capturées. |
| Intervalle avant verrouillage | Filmer la transition après Ctrl + L. | Chercher une action possible avant l'écran de verrouillage. Un seul essai ne prouve pas l'absence d'intervalle. |
| Autre disposition clavier | Sur la machine de test, choisir une disposition sans symbole L et prévoir un retour de secours. | Si X11 ne fournit aucun code pour L au démarrage, GlassLock doit refuser de bloquer. Un changement pendant l'exécution reste à étudier. |
| Observation des frappes par un autre client X11 | Avant le lancement, démarrer `xinput test-xi2 --root`. Utiliser uniquement des frappes de test. | Vérifier la visibilité des événements bruts. GlassLock ne promet pas d'empêcher un logiciel espion. |
| Protection des fichiers | Vérifier le programme, son dossier, les commandes et l'éventuel fichier de démarrage automatique. | Les autres utilisateurs ne doivent pas pouvoir les modifier. Contrôler aussi les droits des groupes et les dossiers du `PATH`. |

Le test d'injection automatisé vérifie un scénario précis. L'absence de shell dans GlassLock ne protège pas contre le remplacement d'un exécutable dans un `PATH` non fiable.

Pour observer les exécutables lancés :

```bash
strace -f -e trace=execve ./gel_all
```

GlassLock appelle directement ses commandes avec leurs arguments. Une commande externe, par exemple `xflock4`, peut elle-même être un script et utiliser un shell.
