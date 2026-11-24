#define _POSIX_C_SOURCE 200809L

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <unistd.h>
#include <errno.h>
#include <poll.h>
#include <signal.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <X11/Xlib.h>
#include <X11/keysym.h>
#include <X11/XKBlib.h>

static volatile sig_atomic_t signal_recu = 0;

/* Le gestionnaire note la demande. Le nettoyage se fait dans main(). */
static void demander_arret(int numero) {
    if (!signal_recu) signal_recu = numero;
}

static int installer_signaux(void) {
    struct sigaction action = {0};
    action.sa_handler = demander_arret;
    sigemptyset(&action.sa_mask);
    const int signaux[] = {SIGTERM, SIGINT, SIGHUP};
    for (size_t i = 0; i < sizeof(signaux) / sizeof(signaux[0]); i++) {
        if (sigaction(signaux[i], &action, NULL) < 0) {
            perror("sigaction");
            return 0;
        }
    }
    return 1;
}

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
    const char *session = getenv("XDG_SESSION_TYPE");
    if (session && strcasecmp(session, "wayland") == 0) {
        fprintf(stderr, "Ce programme necessite une session X11.\n");
        return 1;
    }
    Display *display = XOpenDisplay(NULL);
    if (display == NULL) {
        fprintf(stderr, "Impossible de se connecter a X11.\n");
        return 1;
    }

    Window fenetre = DefaultRootWindow(display);
    KeyCode touche_l = XKeysymToKeycode(display, XK_l);
    if (touche_l == 0) {
        fprintf(stderr, "La touche L est indisponible dans cette disposition.\n");
        XCloseDisplay(display);
        return 1;
    }

    XSelectInput(display, fenetre, KeyPressMask | KeyReleaseMask);

    Bool repetition_detectable = False;
    if (!XkbSetDetectableAutoRepeat(display, True, &repetition_detectable)
        || !repetition_detectable) {
        fprintf(stderr, "Gestion de repetition indisponible.\n");
        XCloseDisplay(display);
        return 1;
    }

    XSync(display, False);

    if (!installer_signaux()) {
        XCloseDisplay(display);
        return 1;
    }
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
    fflush(stdout);
	
    int erreur = 0;
    while (!signal_recu) {
        /* Attendre au plus 100 ms pour traiter aussi un arret sans frappe. */
        if (XPending(display) == 0) {
            struct pollfd entree = {ConnectionNumber(display), POLLIN, 0};
            if (poll(&entree, 1, 100) < 0 && errno != EINTR) {
                perror("poll");
                erreur = 1;
                break;
            }
            continue;
        }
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

            break;
        }
    }

    /* Le verrouilleur Linux doit pouvoir recuperer le clavier et la souris. */
    XUngrabKeyboard(display, CurrentTime);
    XUngrabPointer(display, CurrentTime);
    XSync(display, False);
    XCloseDisplay(display);

    if (signal_recu) {
        printf("Arret demande (signal %d).\n", (int)signal_recu);
    }
    printf("Clavier et souris LIBERES.\nDemande de verrouillage de secours...\n");
    fflush(stdout);
    if (verrouiller_session() != 0) {
        fprintf(stderr, "ECHEC : la session peut rester accessible.\n");
        return 1;
    }
    printf("Demande de verrouillage acceptee. Verifier l'ecran de verrouillage.\n");
    if (erreur) return 1;
    return signal_recu ? 128 + (int)signal_recu : 0;
}

