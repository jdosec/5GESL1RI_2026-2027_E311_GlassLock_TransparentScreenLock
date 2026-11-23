#!/usr/bin/env python3
"""Gel clavier/souris X11, puis verrouillage avec Ctrl + L. Sans sudo ni pip."""

import ctypes as ct
from ctypes.util import find_library
import os
import subprocess
import sys


class XKeyEvent(ct.Structure):
    _fields_ = [
        ("type", ct.c_int), ("serial", ct.c_ulong),
        ("send_event", ct.c_int), ("display", ct.c_void_p),
        ("window", ct.c_ulong), ("root", ct.c_ulong),
        ("subwindow", ct.c_ulong), ("time", ct.c_ulong),
        ("x", ct.c_int), ("y", ct.c_int),
        ("x_root", ct.c_int), ("y_root", ct.c_int),
        ("state", ct.c_uint), ("keycode", ct.c_uint),
        ("same_screen", ct.c_int),
    ]


class XEvent(ct.Union):
    _fields_ = [("xkey", XKeyEvent), ("pad", ct.c_long * 24)]


def charger_x11():
    x11 = ct.CDLL(find_library("X11") or "libX11.so.6")

    def declarer(nom, retour, *arguments):
        fonction = getattr(x11, nom)
        fonction.restype = retour
        fonction.argtypes = list(arguments)

    declarer("XOpenDisplay", ct.c_void_p, ct.c_char_p)
    declarer("XDefaultRootWindow", ct.c_ulong, ct.c_void_p)
    declarer("XKeysymToKeycode", ct.c_ubyte, ct.c_void_p, ct.c_ulong)
    declarer("XSelectInput", ct.c_int, ct.c_void_p, ct.c_ulong, ct.c_long)
    declarer("XkbSetDetectableAutoRepeat", ct.c_int,
             ct.c_void_p, ct.c_int, ct.POINTER(ct.c_int))
    declarer("XGrabPointer", ct.c_int, ct.c_void_p, ct.c_ulong, ct.c_int,
             ct.c_uint, ct.c_int, ct.c_int, ct.c_ulong, ct.c_ulong, ct.c_ulong)
    declarer("XGrabKeyboard", ct.c_int, ct.c_void_p, ct.c_ulong,
             ct.c_int, ct.c_int, ct.c_int, ct.c_ulong)
    declarer("XNextEvent", ct.c_int, ct.c_void_p, ct.POINTER(XEvent))
    for nom in ("XUngrabKeyboard", "XUngrabPointer"):
        declarer(nom, ct.c_int, ct.c_void_p, ct.c_ulong)
    declarer("XSync", ct.c_int, ct.c_void_p, ct.c_int)
    declarer("XCloseDisplay", ct.c_int, ct.c_void_p)
    return x11


def verrouiller_session():
    bureau = (os.environ.get("XDG_CURRENT_DESKTOP")
              or os.environ.get("XDG_SESSION_DESKTOP") or "inconnu")
    print(f"Environnement de bureau detecte : {bureau}", flush=True)
    nom = bureau.lower()
    commandes = []
    if "cinnamon" in nom:
        commandes = [["cinnamon-screensaver-command", "--lock"]]
    elif "xfce" in nom:
        commandes = [["xflock4"], ["xfce4-screensaver-command", "--lock"]]
    elif "mate" in nom:
        commandes = [["mate-screensaver-command", "--lock"]]
    elif "kde" in nom or "plasma" in nom:
        commandes = [[outil, "org.kde.screensaver", "/ScreenSaver", "Lock"]
                     for outil in ("qdbus6", "qdbus-qt6", "qdbus")]
    elif "gnome" in nom:
        commandes = [["gdbus", "call", "--session",
                      "--dest", "org.gnome.Shell.ScreenShield",
                      "--object-path", "/org/gnome/ScreenSaver",
                      "--method", "org.gnome.ScreenSaver.Lock"]]
    commandes += [["xdg-screensaver", "lock"], ["loginctl", "lock-session"]]
    for commande in commandes:
        try:
            if subprocess.run(commande, check=False).returncode == 0:
                return True
        except OSError:
            continue
    print("Aucune commande de verrouillage n'a reussi.", file=sys.stderr)
    return False


def main():
    if not sys.platform.startswith("linux"):
        raise RuntimeError("Ce programme necessite Linux et une session X11.")
    if os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland":
        raise RuntimeError("Ce programme necessite une session X11, comme gel_all.c.")
    x11 = charger_x11()
    display = x11.XOpenDisplay(None)
    if not display:
        raise RuntimeError("Impossible de se connecter a X11.")

    try:
        fenetre = x11.XDefaultRootWindow(display)
        touche_l = x11.XKeysymToKeycode(display, ord("l"))
        x11.XSelectInput(display, fenetre, 3)  # KeyPressMask | KeyReleaseMask
        repetition = ct.c_int()
        if (not x11.XkbSetDetectableAutoRepeat(display, 1, ct.byref(repetition))
                or not repetition.value):
            raise RuntimeError("Gestion de repetition indisponible.")
        x11.XSync(display, 0)
        print("Programme actif. Ctrl + L pour verrouiller la session.", flush=True)

        # Souris synchrone (gelee), clavier asynchrone (lu uniquement ici).
        if x11.XGrabPointer(display, fenetre, 0, (1 << 6) | (1 << 2) | (1 << 3),
                            0, 1, 0, 0, 0) != 0:
            raise RuntimeError("Capture souris impossible.")
        if x11.XGrabKeyboard(display, fenetre, 0, 1, 1, 0) != 0:
            raise RuntimeError("Capture clavier impossible.")
        print("Clavier et souris BLOQUES.", flush=True)

        evenement = XEvent()
        action_en_attente = False
        while True:
            x11.XNextEvent(display, ct.byref(evenement))
            touche = evenement.xkey
            if touche.keycode != touche_l:
                continue
            if touche.type == 2 and touche.state & 4:  # KeyPress, ControlMask
                action_en_attente = True
            elif touche.type == 3 and action_en_attente:  # KeyRelease de L
                break
    finally:
        # Liberer aussi les entrees en cas d'erreur ou d'interruption Python.
        x11.XUngrabKeyboard(display, 0)
        x11.XUngrabPointer(display, 0)
        x11.XSync(display, 0)
        x11.XCloseDisplay(display)

    print("Clavier et souris LIBERES.\nVerrouillage de la session...", flush=True)
    if not verrouiller_session():
        print("Echec du verrouillage.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError) as erreur:
        print(erreur, file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
