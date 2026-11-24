"""Tests Linux isoles : X11 virtuel et fausses commandes de verrouillage.

Lancement depuis le projet : python3 -m unittest discover -s tests -v
Aucun verrouillage de la session reelle n'est demande.
"""

import os
from pathlib import Path
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

if not sys.platform.startswith("linux"):
    raise unittest.SkipTest("Ces tests necessitent Linux et Xvfb.")

import gel_all


PROJET = Path(__file__).resolve().parents[1]


def setUpModule():
    global dossier, serveur, affichage, binaire, xdotool
    for outil in ("gcc", "Xvfb", "xdotool"):
        if not shutil.which(outil):
            raise unittest.SkipTest(f"Outil manquant : {outil}")
    dossier = tempfile.TemporaryDirectory(prefix="glasslock-tests-")
    unittest.addModuleCleanup(dossier.cleanup)
    binaire = Path(dossier.name) / "gel_all"
    subprocess.run(["gcc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                    str(PROJET / "gel_all.c"), "-lX11", "-o", str(binaire)],
                   check=True, capture_output=True, text=True)
    xdotool = shutil.which("xdotool")

    # Xvfb choisit un ecran libre. On ne reutilise jamais le DISPLAY du bureau.
    lecture, ecriture = os.pipe()
    try:
        serveur = subprocess.Popen(
            ["Xvfb", "-displayfd", str(ecriture), "-screen", "0", "800x600x24",
             "-nolisten", "tcp", "-nolisten", "unix"], pass_fds=(ecriture,),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        unittest.addModuleCleanup(arreter, serveur)
        if not select.select([lecture], [], [], 5)[0]:
            raise RuntimeError("Le serveur X11 virtuel ne demarre pas.")
        numero = os.read(lecture, 32).decode().strip()
        if not numero.isdigit():
            raise RuntimeError("Numero d'ecran X11 virtuel invalide.")
        affichage = f":{numero}"
    finally:
        os.close(lecture)
        os.close(ecriture)


def arreter(processus):
    if processus.poll() is None:
        processus.kill()
    processus.wait(timeout=5)


class ScenariosSecurite:
    def setUp(self):
        espace = tempfile.TemporaryDirectory(dir=dossier.name)
        self.addCleanup(espace.cleanup)
        self.espace = Path(espace.name)
        self.outils = self.espace / "bin"
        self.outils.mkdir()
        self.journal = self.espace / "appels.txt"
        self.capture = self.espace / "sortie.txt"
        self.env = dict(os.environ, DISPLAY=affichage, XDG_SESSION_TYPE="x11",
                        XDG_CURRENT_DESKTOP="glasslock-test", PATH=str(self.outils),
                        GLASSLOCK_TEST_LOG=str(self.journal))
        self.configurer({"xdg-screensaver": 0, "loginctl": 0})
        self.x11 = gel_all.charger_x11()
        self.display = self.x11.XOpenDisplay(affichage.encode())
        self.assertTrue(self.display)
        self.addCleanup(self.x11.XCloseDisplay, self.display)

    def configurer(self, commandes):
        for chemin in self.outils.iterdir():
            chemin.unlink()
        for nom, code in commandes.items():
            chemin = self.outils / nom
            chemin.write_text(
                f'#!/bin/sh\nprintf "%s\\n" "{nom}" >> "$GLASSLOCK_TEST_LOG"\n'
                f'exit {code}\n', encoding="utf-8")
            chemin.chmod(0o700)

    def sortie(self):
        return self.capture.read_text(encoding="utf-8", errors="replace")

    def appels(self):
        return self.journal.read_text().splitlines() if self.journal.exists() else []

    def lancer(self):
        with self.capture.open("wb") as flux:
            processus = subprocess.Popen(self.commande, env=self.env,
                                         stdout=flux, stderr=subprocess.STDOUT)
        self.addCleanup(arreter, processus)
        limite = time.monotonic() + 5
        while time.monotonic() < limite:
            if "Clavier et souris BLOQUES." in self.sortie():
                self.verifier_entrees(libres=False)
                return processus
            if processus.poll() is not None:
                break
            time.sleep(0.02)
        self.fail(f"Le blocage ne demarre pas : {self.sortie()}")

    def verifier_entrees(self, libres):
        fenetre = self.x11.XDefaultRootWindow(self.display)
        clavier = self.x11.XGrabKeyboard(self.display, fenetre, 0, 1, 1, 0)
        if clavier == 0:
            self.x11.XUngrabKeyboard(self.display, 0)
        souris = self.x11.XGrabPointer(self.display, fenetre, 0, 0, 1, 1, 0, 0, 0)
        if souris == 0:
            self.x11.XUngrabPointer(self.display, 0)
        self.x11.XSync(self.display, 0)
        # 0 = succes ; 1 = deja capture par une autre connexion X11.
        self.assertEqual((clavier, souris), (0, 0) if libres else (1, 1))

    def raccourci(self, touches="ctrl+l"):
        subprocess.run([xdotool, "key", "--clearmodifiers", touches], env=self.env,
                       check=True, capture_output=True, timeout=5)

    def attendre(self, processus, code):
        self.assertEqual(processus.wait(timeout=5), code, self.sortie())
        self.verifier_entrees(libres=True)

    def verifier_signal(self, numero):
        processus = self.lancer()
        processus.send_signal(numero)
        self.attendre(processus, 128 + numero)
        self.assertEqual(self.appels(), ["xdg-screensaver"])
        self.assertIn("Demande de verrouillage acceptee", self.sortie())

    def test_ctrl_l_demande_le_verrouillage(self):
        processus = self.lancer()
        self.raccourci()
        self.attendre(processus, 0)
        self.assertEqual(self.appels(), ["xdg-screensaver"])

    def test_l_sans_ctrl_ne_termine_pas(self):
        processus = self.lancer()
        self.raccourci("l")
        time.sleep(0.15)
        self.assertIsNone(processus.poll())
        self.verifier_entrees(libres=False)
        self.assertEqual(self.appels(), [])
        self.raccourci()
        self.attendre(processus, 0)

    def test_sigterm_sans_frappe(self):
        self.verifier_signal(signal.SIGTERM)

    def test_sigint_sans_frappe(self):
        self.verifier_signal(signal.SIGINT)

    def test_sighup_sans_frappe(self):
        self.verifier_signal(signal.SIGHUP)

    def test_repli_apres_echecs(self):
        self.env["XDG_CURRENT_DESKTOP"] = "xfce"
        self.configurer({"xflock4": 1, "xfce4-screensaver-command": 1,
                         "xdg-screensaver": 1, "loginctl": 0})
        processus = self.lancer()
        self.raccourci()
        self.attendre(processus, 0)
        self.assertEqual(self.appels(), ["xflock4", "xfce4-screensaver-command",
                                         "xdg-screensaver", "loginctl"])

    def test_echec_total_signale(self):
        self.configurer({"xdg-screensaver": 1, "loginctl": 1})
        processus = self.lancer()
        self.raccourci()
        self.attendre(processus, 1)
        self.assertEqual(self.appels(), ["xdg-screensaver", "loginctl"])
        self.assertIn("ECHEC : la session peut rester accessible", self.sortie())

    def test_echec_apres_signal_signale(self):
        self.configurer({"xdg-screensaver": 1, "loginctl": 1})
        processus = self.lancer()
        processus.send_signal(signal.SIGTERM)
        self.attendre(processus, 1)
        self.assertEqual(self.appels(), ["xdg-screensaver", "loginctl"])

    def test_commandes_absentes(self):
        self.configurer({})
        processus = self.lancer()
        self.raccourci()
        self.attendre(processus, 1)
        self.assertIn("ECHEC", self.sortie())

    def test_sigkill_reste_une_limite(self):
        processus = self.lancer()
        processus.kill()
        self.attendre(processus, -signal.SIGKILL)
        self.assertEqual(self.appels(), [])

    def test_variable_bureau_non_executee(self):
        preuve = self.espace / "injection"
        self.env["XDG_CURRENT_DESKTOP"] = f"xfce; touch {preuve}"
        self.configurer({"xflock4": 0})
        processus = self.lancer()
        self.raccourci()
        self.attendre(processus, 0)
        self.assertEqual(self.appels(), ["xflock4"])
        self.assertFalse(preuve.exists())

    def test_seconde_instance_ne_libere_pas_la_premiere(self):
        processus = self.lancer()
        seconde = subprocess.run(self.commande, env=self.env, capture_output=True,
                                 text=True, timeout=5)
        self.assertEqual(seconde.returncode, 1)
        self.assertIn("Capture souris impossible", seconde.stderr)
        self.assertEqual(self.appels(), [])
        self.verifier_entrees(libres=False)
        processus.send_signal(signal.SIGTERM)
        self.attendre(processus, 128 + signal.SIGTERM)

    def test_refus_wayland(self):
        self.env["XDG_SESSION_TYPE"] = "wayland"
        resultat = subprocess.run(self.commande, env=self.env, capture_output=True,
                                  text=True, timeout=5)
        self.assertEqual(resultat.returncode, 1)
        self.assertIn("X11", resultat.stderr)
        self.assertEqual(self.appels(), [])

    def test_absence_affichage(self):
        self.env["DISPLAY"] = ":65530"
        resultat = subprocess.run(self.commande, env=self.env, capture_output=True,
                                  text=True, timeout=5)
        self.assertEqual(resultat.returncode, 1)
        self.assertIn("Impossible de se connecter", resultat.stderr)
        self.assertEqual(self.appels(), [])


class TestsC(ScenariosSecurite, unittest.TestCase):
    @property
    def commande(self):
        return [str(binaire)]


class TestsPython(ScenariosSecurite, unittest.TestCase):
    @property
    def commande(self):
        return [sys.executable, str(PROJET / "gel_all.py")]


if __name__ == "__main__":
    unittest.main()
