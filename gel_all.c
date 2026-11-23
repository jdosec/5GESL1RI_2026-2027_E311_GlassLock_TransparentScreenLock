#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <unistd.h>
#include <errno.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <X11/Xlib.h>
#include <X11/keysym.h>
#include <X11/XKBlib.h>

/* Recherche insensible a la casse : "X-Cinnamon", "XFCE", "KDE", etc. */
static int contient(const char *texte, const char *mot) {
    if (!texte || !mot) return 0;
    size_t taille = strlen(mot);
    for (; *texte; texte++) {
        if (strncasecmp(texte, mot, taille) == 0) return 1;
    }
    return 0;
}

/* Lance une commande sans shell et recupere son code de retour. */
static int executer(char *const argv[]) {
    pid_t pid = fork();
    if (pid < 0) {
        perror("fork");
        return 0;
    }
    if (pid == 0) {
        execvp(argv[0], argv);
        _exit(127);
    }

    int statut;
    while (waitpid(pid, &statut, 0) < 0) {
        if (errno == EINTR) continue;
        perror("waitpid");
        return 0;
    }
    return WIFEXITED(statut) && WEXITSTATUS(statut) == 0;
}

/* Une commande adaptee au bureau, puis des solutions de repli. */
static int verrouiller_session(void) {
    const char *bureau = getenv("XDG_CURRENT_DESKTOP");
    if (!bureau || !*bureau) bureau = getenv("XDG_SESSION_DESKTOP");
    if (!bureau) bureau = "inconnu";

    printf("Environnement de bureau detecte : %s\n", bureau);
    fflush(stdout);

    if (contient(bureau, "cinnamon")) {
        char *const cmd[] = {"cinnamon-screensaver-command", "--lock", NULL};
        if (executer(cmd)) return 0;
    } else if (contient(bureau, "xfce")) {
        char *const cmd[] = {"xflock4", NULL};
        if (executer(cmd)) return 0;
        char *const cmd2[] = {"xfce4-screensaver-command", "--lock", NULL};
        if (executer(cmd2)) return 0;
    } else if (contient(bureau, "mate")) {
        char *const cmd[] = {"mate-screensaver-command", "--lock", NULL};
        if (executer(cmd)) return 0;
    } else if (contient(bureau, "kde") || contient(bureau, "plasma")) {
        char *const cmd[] = {"qdbus6", "org.kde.screensaver", "/ScreenSaver", "Lock", NULL};
        if (executer(cmd)) return 0;
        char *const cmd2[] = {"qdbus-qt6", "org.kde.screensaver", "/ScreenSaver", "Lock", NULL};
        if (executer(cmd2)) return 0;
        char *const cmd3[] = {"qdbus", "org.kde.screensaver", "/ScreenSaver", "Lock", NULL};
        if (executer(cmd3)) return 0;
    } else if (contient(bureau, "gnome")) {
        char *const cmd[] = {
            "gdbus", "call", "--session",
            "--dest", "org.gnome.Shell.ScreenShield",
            "--object-path", "/org/gnome/ScreenSaver",
            "--method", "org.gnome.ScreenSaver.Lock", NULL
        };
        if (executer(cmd)) return 0;
    }

    /* Repli generique si l'environnement n'est pas reconnu ou la commande echoue. */
    char *const xdg[] = {"xdg-screensaver", "lock", NULL};
    if (executer(xdg)) return 0;

    char *const loginctl[] = {"loginctl", "lock-session", NULL};
    if (executer(loginctl)) return 0;

    fprintf(stderr, "Aucune commande de verrouillage n'a reussi.\n");
    return 1;
}


int main(void) {
    Display *display = XOpenDisplay(NULL);
    if (display == NULL) {
        fprintf(stderr, "Impossible de se connecter a X11.\n");
        return 1;
    }

    Window fenetre = DefaultRootWindow(display);
    KeyCode touche_l = XKeysymToKeycode(display, XK_l);

    XSelectInput(display, fenetre, KeyPressMask | KeyReleaseMask);

    Bool repetition_detectable = False;
    if (!XkbSetDetectableAutoRepeat(display, True, &repetition_detectable)
        || !repetition_detectable) {
        fprintf(stderr, "Gestion de repetition indisponible.\n");
        XCloseDisplay(display);
        return 1;
    }

    XSync(display, False);

    printf("Programme actif. Ctrl + L pour verrouiller la session.\n");

    int touche_enfoncee = 0;
    int action_en_attente = 0;

    XEvent evenement;
	
    //bloquer les peripheriques

    int souris = XGrabPointer(
        display, fenetre, False,
        PointerMotionMask | ButtonPressMask | ButtonReleaseMask,
        GrabModeSync, GrabModeAsync,
        None, None, CurrentTime
    );

    if (souris != GrabSuccess) {
        fprintf(stderr, "Capture souris impossible.\n");
		XCloseDisplay(display);
        return 1;
    }

    int clavier = XGrabKeyboard( display, fenetre, False,
        GrabModeAsync, GrabModeAsync, CurrentTime
    );

    if (clavier != GrabSuccess) {
        XUngrabPointer(display, CurrentTime);
        fprintf(stderr, "Capture clavier impossible.\n");
		XCloseDisplay(display);
        return 1;
    }
	
	printf("Clavier et souris BLOQUES.\n");
	
    while (1) {
        XNextEvent(display, &evenement);

        // Detection de Ctrl + L
        if (evenement.type == KeyPress && evenement.xkey.keycode == touche_l
            && (evenement.xkey.state & ControlMask) && !touche_enfoncee) {

            touche_enfoncee = 1;
            action_en_attente = 1;
        }

        // Attendre le relachement de L
        if (evenement.type == KeyRelease && evenement.xkey.keycode == touche_l) {
            touche_enfoncee = 0;

            if (!action_en_attente)
                continue;

            action_en_attente = 0;

            // CTRL + L : liberer les peripheriques et verrouiller la session

            XUngrabKeyboard(display, CurrentTime);
            XUngrabPointer(display, CurrentTime);
            XSync(display, False);

            printf("Clavier et souris LIBERES.\n");

            // Verrouiller la session Linux
            printf("Verrouillage de la session...\n");

            if (verrouiller_session() != 0) {
                fprintf(stderr, "Echec du verrouillage.\n");
            }
            fflush(stdout);
			break;
        }
    }

    XCloseDisplay(display);
    return 0;
}

