# PipTele-multiscreen — la télévision de la Freebox sur le PC, avec incrustations (PIP) et enregistrement.
# Copyright (C) 2026 Hervé Magnien <herve.magnien@gmail.com>
# Code source : https://github.com/RVMAG/PipTele-multiscreen
#
# Ce programme est un logiciel libre : vous pouvez le redistribuer et/ou le modifier selon les termes de la
# Licence publique générale GNU (GNU GPL) publiée par la Free Software Foundation, version 3 de la licence ou
# (à votre choix) toute version ultérieure.
# Ce programme est distribué dans l'espoir qu'il sera utile, mais SANS AUCUNE GARANTIE, sans même la garantie
# implicite de QUALITÉ MARCHANDE ou d'ADÉQUATION À UN USAGE PARTICULIER. Voir la GNU GPL pour plus de détails.
# Vous devez avoir reçu une copie de la GNU GPL avec ce programme (fichier LICENSE) ; sinon, voir
# <https://www.gnu.org/licenses/>.
#
# SPDX-License-Identifier: GPL-3.0-or-later
"""PipTele-multiscreen (nommée ainsi le 03/12/2026 ; auparavant PipTv-for-Free, et avant RV.TV) : la télé de la Freebox dans une fenêtre sans barre, épinglable. Affichage en Qt (PySide6).

Version Qt du 19/11/2026, style « Studio télé » (choisi parmi trois maquettes) : noir profond, grands
caractères ; la chaîne choisie ressort en relief avec un halo bleu, les boutons actifs s'allument, les petites
images sont cerclées de vert ; plus de case de recherche dans la liste (le texte tapé s'écrit en haut). Elle a
d'abord été écrite en verre dépoli de Windows (copie dans code_retire/), jugé sans l'effet « liquid glass » voulu.
Mêmes fonctions que la version tkinter RV.TV.pyw, mêmes réglages (reglages.json).

Commandes
  ☰ (languette) ou L ........ ouvrir / fermer la liste des chaînes (taper un nom ou un numéro pour filtrer)
  📌 (languette) ou P ....... épingler : la télé reste à sa place, par-dessus les autres fenêtres
  Glisser l'image ou la languette  déplacer la télé (sauf épinglée)
  Glisser un bord ou un coin  changer la taille (format 16/9 gardé)
  Double-clic ............... plein écran (Échap pour revenir) : languette, liste, menu PIP et aide
                              disparaissent ; les petites images déjà ouvertes restent incrustées (✕ ou
                              clic pour échanger), aucune ne s'ouvre ; le clic droit garde son menu
  Clic droit ................ menu (chaînes, qualité, épingler, son, PIP, fermer)
  Molette / + - ............. volume        M ou clic molette : couper le son
  Flèches haut / bas ........ chaîne suivante / précédente
  Chiffres .................. aller à une chaîne par son numéro (ex. 1 puis 4 = CNews)
  ● (languette) ou R ........ enregistrer / arrêter ; l'enregistrement garde sa chaîne même si l'on zappe
  ● (liste des chaînes) ..... enregistrer cette chaîne-là, même hors de l'écran ; ■ en face d'elle arrête ;
                              un seul enregistrement à la fois (un autre ● arrête le premier)
  Haut-parleur (languette) .. couper le son ; un second clic le remet (comme M)
  PIP (languette) ........... au survol, menu à droite : PIP 1, PIP 2, PIP 3, vierges au départ ; la souris
                              arrêtée sur une ligne (ou ›) ouvre la liste des chaînes de ce PIP ; la chaîne
                              choisie s'affiche et reste retenue. Un clic sur une ligne ouvre la petite image
                              (sans son) ou la ferme ; sur une ligne vierge, il ouvre sa liste.
                              PIP 1 bas droit, PIP 2 bas gauche, PIP 3 haut droit ; ✕ (au survol) la ferme ; ● rouge du bandeau : enregistre sa chaîne (■ arrête,
                              absent en plein écran). Bulle des messages : en haut au centre de l'image.
                              Dernière ligne, Disposition : Incrustée (dans l'image) ou Aéro (hors de l'image,
                              collées aux bords haut, bas ou droit de la télé ; glissées, elles courent le long
                              des bords ; sans place de leur côté, à un autre bord ; incrustées en plein écran
                              ou sans place à aucun bord)
  Clic sur une petite image . sa chaîne passe en grand (avec le son), la grande prend sa place
  Flèche en cercle (lang.) .. échanger : la dernière petite image touchée passe en grand, la grande en petit
  Flèche ↓ (languette) ...... réduire : la télé passe en icône près de l'horloge (le son continue)
  ? (languette) ............. notes de version et aide (✕, Échap ou ? pour fermer), à droite de la télé sur
                              toute sa hauteur ; A− A+, Ctrl + molette, Ctrl + + − : taille du texte
  ⏻ (languette) ............. éteindre PipTele-multiscreen
  v1.0 (coin bas droit) ..... numéro de version écrit en tout petit et transparent dans l'image ;
                              caché quand PIP 1 occupe ce coin
"""
import ctypes
import html
import json
import math
import os
import re
import sys
import time
import traceback
import urllib.request
from ctypes import wintypes

ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER_VLC = os.path.join(ICI, "vlc")
os.environ["PYTHON_VLC_LIB_PATH"] = os.path.join(DOSSIER_VLC, "libvlc.dll")
os.environ["PYTHON_VLC_MODULE_PATH"] = os.path.join(DOSSIER_VLC, "plugins")
os.add_dll_directory(DOSSIER_VLC)
sys.path.insert(0, os.path.join(ICI, "lib"))
# coordonnées en pixels réels de l'écran, comme les appels faits à Windows (écrans, position, taille)
os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "0"

import vlc  # noqa: E402
from PySide6.QtCore import (QAbstractListModel, QEvent, QModelIndex, QPoint, QPointF, QRect, QRectF, QSize,  # noqa: E402
                            Qt, QTimer)
from PySide6.QtGui import (QAction, QActionGroup, QColor, QCursor, QFont, QFontMetrics, QGuiApplication,  # noqa: E402
                           QIcon, QImage, QLinearGradient, QPainter, QPalette, QPen, QRadialGradient)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QFrame, QHBoxLayout, QLabel, QLineEdit,  # noqa: E402
                               QListView, QMenu, QStyle, QStyledItemDelegate, QTextBrowser, QVBoxLayout, QWidget)

VERSION = "PipTele-multiscreen v1.0"  # écrit en tout petit au pied de la liste des chaînes (19/11/2026)
__version__ = "1.0"
__author__ = "Hervé Magnien"
__email__ = "herve.magnien@gmail.com"
__license__ = "GPL-3.0-or-later"
__copyright__ = "Copyright (C) 2026 Hervé Magnien"
LISTE_FREEBOX = "http://mafreebox.freebox.fr/freeboxtv/playlist.m3u"
FICHIER_REGLAGES = os.path.join(ICI, "reglages.json")
FICHIER_CHAINES = os.path.join(ICI, "chaines.json")
FICHIER_ERREURS = os.path.join(ICI, "erreurs.txt")
DOSSIER_VIDEOS = os.path.join(os.path.expanduser("~"), "Videos")
ROUGE = "#e74c3c"
QUALITES = ["auto", "HD", "standard", "bas débit"]  # image regardée : qualité choisie, puis celles-ci
QUALITES_ENREGISTREMENT = ["HD", "auto", "standard", "bas débit"]  # enregistrement : HD d'abord (16/11/2026)
ESSAI_FLUX = 8  # secondes : un flux refusé dans ce délai fait passer au suivant (CNews : HD refusée)
# petites images (PIP) : 3 au plus, rangées dans cet ordre de coins (demande du 19/11/2026) ; vierges tant
# qu'aucune chaîne ne leur est choisie. Un PIP 4 a été essayé le 02/12/2026 : la Freebox n'envoie que 4 chaînes à
# la fois, grande image comprise (PIP 4 « indisponible ») ; décision : on reste à 3 (copie dans code_retire/)
COINS_PIP = ("bas droite", "bas gauche", "haut droite")
# disposition des petites images, au choix dans le menu PIP (demande du 02/12/2026) : « incrustee » dans les
# coins de l'image ; « aero » hors de l'image, collées aux bords haut, bas ou droit de la télé, glissées le long
# (place retenue : bord et part du bord, de 0 à 1). En plein écran ou sans place autour : incrustées.
DISPOSITIONS_PIP = ("incrustee", "aero")
NOMS_DISPOSITIONS = {"incrustee": "Incrustée", "aero": "Aéro"}
BORDS_AERO = ("haut", "bas", "droite")
PLACES_AERO = {1: ("droite", 1.0), 2: ("bas", 0.0), 3: ("droite", 0.0)}  # suivent les coins de COINS_PIP
LIGNE_DISPOSITION = len(COINS_PIP) + 1  # ligne du menu PIP sous PIP 1, 2, 3
RAPPORT = 16 / 9
LARGEUR_MINI = 320  # télé la plus petite : 320×180 ; les boutons de la languette y restent lisibles
# télé de 640×360 (taille de départ) : languette et boutons à leur taille normale ; plus haute, ils grandissent
# d'autant, plein écran compris (demande du 21/11/2026)
HAUTEUR_REPERE = 360
TEXTE = "#e6e6e6"
GRIS = "#8a8a8a"
DORE = "#f2c94c"
BLEU = "#2f80ed"
# vert : troisième couleur, avec le rouge et le bleu (demande du 19/11/2026) ; survol des lignes, PIP ouverts
VERT = "#2ecc71"
VERT_CLAIR = "#5fe39a"

# --- style « Studio télé » (choix du 19/11/2026, après le verre dépoli, qui n'avait pas l'effet voulu) --
# noir profond, grands caractères ; la chaîne choisie ressort en relief avec un halo bleu, les boutons actifs
# s'allument (rouge, vert, bleu, doré), les petites images sont cerclées de vert
NOIR = QColor("#050608")
NOIR_HAUT = QColor("#0c0f15")  # haut des cartes : léger dégradé vers le noir
BORD_CARTE = QColor("#1c212b")
SURVOL = QColor(255, 255, 255, 14)
SELECTION_FOND = QColor("#0e1626")
BLEU_VIF = QColor("#4c8dff")
ROUGE_VIF = "#ff5a4a"
PUCE = QColor("#151922")  # fond des numéros de chaîne
ICONE_ETEINTE = "#7f8794"  # bouton au repos
SURVOL_ROUGE = QColor(192, 57, 43, 220)

REGLAGES_DEFAUT = {
    "x": None, "y": None, "largeur": 640,
    "volume": 70, "chaine": None, "qualite": "auto", "epingle": False,
}

CURSEURS = {
    "n": Qt.SizeVerCursor, "s": Qt.SizeVerCursor, "e": Qt.SizeHorCursor, "w": Qt.SizeHorCursor,
    "nw": Qt.SizeFDiagCursor, "se": Qt.SizeFDiagCursor, "ne": Qt.SizeBDiagCursor, "sw": Qt.SizeBDiagCursor,
}

# icônes de la police de Windows (Segoe MDL2 Assets)
ICONE_REDUIRE, ICONE_SON, ICONE_MUET = chr(0xE70D), chr(0xE767), chr(0xE74F)
ICONE_ECHANGER, ICONE_ETEINDRE = chr(0xE72C), chr(0xE7E8)

# --- Windows -------------------------------------------------------------------
user32 = ctypes.windll.user32
dwmapi = ctypes.windll.dwmapi
GA_ROOT = 2
SW_MINIMIZE = 6
MONITOR_DEFAULTTONULL = 0
MONITOR_DEFAULTTONEAREST = 2


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]


user32.GetAncestor.restype = wintypes.HWND
user32.GetAncestor.argtypes = [wintypes.HWND, ctypes.c_uint]
user32.WindowFromPoint.restype = wintypes.HWND
user32.WindowFromPoint.argtypes = [wintypes.POINT]
user32.MonitorFromWindow.restype = wintypes.HANDLE
user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
user32.MonitorFromPoint.restype = wintypes.HANDLE
user32.MonitorFromPoint.argtypes = [wintypes.POINT, wintypes.DWORD]
user32.GetMonitorInfoW.argtypes = [wintypes.HANDLE, ctypes.POINTER(MONITORINFO)]
user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.IsIconic.argtypes = [wintypes.HWND]
user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                                ctypes.c_int, ctypes.c_uint]
dwmapi.DwmSetWindowAttribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
SWP_NOSIZE, SWP_NOMOVE, SWP_NOACTIVATE = 0x0001, 0x0002, 0x0010
HWND_TOPMOST, HWND_NOTOPMOST = wintypes.HWND(-1), wintypes.HWND(-2)


COINS_CARRES, COINS_RONDS, COINS_PETITS = 1, 2, 3  # coins des fenêtres tracés par Windows 11


def arrondir(widget, coins=COINS_PETITS, bordure=None):
    """Coins des fenêtres par Windows 11 (carrés, ronds, ou petits ronds) ; bordure : couleur du fin contour
    tracé par Windows."""
    hwnd = int(widget.winId())
    valeur = ctypes.c_int(coins)
    dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(valeur), 4)
    if bordure is not None:
        c = QColor(bordure)
        couleur = ctypes.c_uint(c.red() | c.green() << 8 | c.blue() << 16)
        dwmapi.DwmSetWindowAttribute(hwnd, 34, ctypes.byref(couleur), 4)


def au_dessus(widget, oui):
    """Toujours au premier plan (épinglée, plein écran) ou non, sans recréer la fenêtre."""
    user32.SetWindowPos(int(widget.winId()), HWND_TOPMOST if oui else HWND_NOTOPMOST, 0, 0, 0, 0,
                        SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)


# --- icône près de l'horloge (zone de notification, à droite de la barre des tâches) ----
kernel32 = ctypes.windll.kernel32
shell32 = ctypes.windll.shell32
WNDPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, wintypes.HWND, ctypes.c_uint, wintypes.WPARAM, wintypes.LPARAM)


class WNDCLASSW(ctypes.Structure):
    _fields_ = [("style", ctypes.c_uint), ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int),
                ("cbWndExtra", ctypes.c_int), ("hInstance", wintypes.HINSTANCE), ("hIcon", wintypes.HICON),
                ("hCursor", wintypes.HANDLE), ("hbrBackground", wintypes.HBRUSH),
                ("lpszMenuName", wintypes.LPCWSTR), ("lpszClassName", wintypes.LPCWSTR)]


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("hWnd", wintypes.HWND), ("uID", ctypes.c_uint),
                ("uFlags", ctypes.c_uint), ("uCallbackMessage", ctypes.c_uint), ("hIcon", wintypes.HICON),
                ("szTip", ctypes.c_wchar * 128), ("dwState", wintypes.DWORD), ("dwStateMask", wintypes.DWORD),
                ("szInfo", ctypes.c_wchar * 256), ("uVersion", ctypes.c_uint),
                ("szInfoTitle", ctypes.c_wchar * 64), ("dwInfoFlags", wintypes.DWORD),
                ("guidItem", ctypes.c_byte * 16), ("hBalloonIcon", wintypes.HICON)]


kernel32.GetModuleHandleW.restype = wintypes.HMODULE
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
user32.DefWindowProcW.restype = ctypes.c_ssize_t
user32.DefWindowProcW.argtypes = [wintypes.HWND, ctypes.c_uint, wintypes.WPARAM, wintypes.LPARAM]
user32.RegisterClassW.argtypes = [ctypes.POINTER(WNDCLASSW)]
user32.CreateWindowExW.restype = wintypes.HWND
user32.CreateWindowExW.argtypes = [wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD,
                                   ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.HWND,
                                   wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID]
user32.DestroyWindow.argtypes = [wintypes.HWND]
user32.LoadImageW.restype = wintypes.HANDLE
user32.LoadImageW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR, ctypes.c_uint, ctypes.c_int, ctypes.c_int,
                              ctypes.c_uint]
user32.LoadIconW.restype = wintypes.HICON
user32.LoadIconW.argtypes = [wintypes.HINSTANCE, ctypes.c_void_p]
user32.RegisterWindowMessageW.restype = ctypes.c_uint
user32.RegisterWindowMessageW.argtypes = [wintypes.LPCWSTR]
shell32.Shell_NotifyIconW.argtypes = [wintypes.DWORD, ctypes.POINTER(NOTIFYICONDATAW)]
NIM_ADD, NIM_MODIFY, NIM_DELETE = 0, 1, 2


class IconeNotification:
    """Icône de PipTele-multiscreen près de l'horloge pendant que la télé est réduite (demande du 17/11/2026, comme
    Spotify). Un clic dessus (gauche ou droit) fait revenir la télé. Windows signale le clic à une petite
    fenêtre invisible, qui lève le drapeau « clique », lu par la surveillance toutes les 150 ms."""
    MESSAGE = 0x8001  # WM_APP + 1 : messages de l'icône

    def __init__(self, fichier_icone):
        self.visible = False
        self.clique = False
        self.procedure = WNDPROC(self.recevoir)  # gardée en mémoire : Windows l'appelle
        instance = kernel32.GetModuleHandleW(None)
        self.classe = WNDCLASSW()
        self.classe.lpfnWndProc = self.procedure
        self.classe.hInstance = instance
        self.classe.lpszClassName = f"RVTV_icone_{id(self)}"
        if not user32.RegisterClassW(ctypes.byref(self.classe)):
            raise OSError("classe de fenêtre refusée")
        self.hwnd = user32.CreateWindowExW(0, self.classe.lpszClassName, "PipTele-multiscreen", 0, 0, 0, 0, 0,
                                           None, None, instance, None)
        if not self.hwnd:
            raise OSError("fenêtre de l'icône refusée")
        taille = user32.GetSystemMetrics(49)  # SM_CXSMICON : petite icône
        icone = user32.LoadImageW(None, fichier_icone, 1, taille, taille, 0x10)  # IMAGE_ICON, LR_LOADFROMFILE
        self.barre_recreee = user32.RegisterWindowMessageW("TaskbarCreated")
        d = self.donnees = NOTIFYICONDATAW()
        d.cbSize = ctypes.sizeof(d)
        d.hWnd = self.hwnd
        d.uID = 1
        d.uFlags = 0x1 | 0x2 | 0x4  # NIF_MESSAGE, NIF_ICON, NIF_TIP
        d.uCallbackMessage = self.MESSAGE
        d.hIcon = icone or user32.LoadIconW(None, 32512)  # à défaut, l'icône d'application de Windows

    def montrer(self, texte):
        self.clique = False
        self.donnees.szTip = texte[:127]
        shell32.Shell_NotifyIconW(NIM_MODIFY if self.visible else NIM_ADD, ctypes.byref(self.donnees))
        self.visible = True

    def cacher(self):
        if self.visible:
            shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(self.donnees))
            self.visible = False
        self.clique = False

    def recevoir(self, hwnd, message, wparam, lparam):
        try:
            if message == self.MESSAGE and (lparam & 0xFFFF) in (0x0202, 0x0205):  # clic gauche / droit relâché
                self.clique = True
            elif message == self.barre_recreee and self.visible:  # l'Explorateur a redémarré : icône remise
                shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(self.donnees))
        except Exception:
            pass
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    def detruire(self):
        self.cacher()
        user32.DestroyWindow(self.hwnd)


def sortir_icone_du_chevron():
    """Windows 11 range toute nouvelle icône derrière « ^ » : celle de PipTele-multiscreen est mise d'office à côté des
    autres, comme Spotify. Si PipTele-multiscreen a déjà un réglage (décoché à la main), on n'y touche pas."""
    import winreg
    exe = os.path.normcase(sys.executable)
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Control Panel\NotifyIconSettings") as racine:
        for i in range(winreg.QueryInfoKey(racine)[0]):
            nom = winreg.EnumKey(racine, i)
            with winreg.OpenKey(racine, nom, 0, winreg.KEY_READ | winreg.KEY_SET_VALUE) as cle:
                def valeur(n):
                    try:
                        return winreg.QueryValueEx(cle, n)[0]
                    except OSError:
                        return None
                if os.path.normcase(str(valeur("ExecutablePath"))) != exe or valeur("UID") != 1:
                    continue
                if not str(valeur("InitialTooltip") or "").startswith("PipTele-multiscreen"):
                    continue
                if valeur("IsPromoted") is None:
                    winreg.SetValueEx(cle, "IsPromoted", 0, winreg.REG_DWORD, 1)


def ecran_de(point=None, hwnd=None):
    """Rectangles (écran entier, zone utile) du moniteur qui contient le point ou la fenêtre."""
    if hwnd is not None:
        moniteur = user32.MonitorFromWindow(hwnd, MONITOR_DEFAULTTONEAREST)
    else:
        moniteur = user32.MonitorFromPoint(wintypes.POINT(*point), MONITOR_DEFAULTTONEAREST)
    info = MONITORINFO()
    info.cbSize = ctypes.sizeof(info)
    user32.GetMonitorInfoW(moniteur, ctypes.byref(info))
    return info.rcMonitor, info.rcWork


def point_sur_un_ecran(x, y):
    return bool(user32.MonitorFromPoint(wintypes.POINT(int(x), int(y)), MONITOR_DEFAULTTONULL))


# --- Chaînes -------------------------------------------------------------------
def lire_liste_freebox():
    with urllib.request.urlopen(LISTE_FREEBOX, timeout=8) as reponse:
        texte = reponse.read().decode("utf-8", "replace")
    lignes = [ligne.strip() for ligne in texte.splitlines()]
    chaines = {}
    for i, ligne in enumerate(lignes):
        if not ligne.startswith("#EXTINF"):
            continue
        m = re.match(r"#EXTINF:[^,]*,\s*(\d+)\s*-\s*(.+?)\s*\(([^()]*)\)\s*$", ligne)
        if not m:
            continue
        adresse = next((l for l in lignes[i + 1:] if l and not l.startswith("#")), None)
        if not adresse:
            continue
        numero, nom, qualite = m.groups()
        chaine = chaines.setdefault(numero, {"numero": int(numero), "nom": nom, "flux": {}})
        chaine["flux"].setdefault(qualite, adresse)
    return sorted(chaines.values(), key=lambda c: c["numero"])


def charger_chaines():
    """Liste de la Freebox ; à défaut, la dernière liste gardée sur le disque."""
    try:
        chaines = lire_liste_freebox()
        if chaines:
            with open(FICHIER_CHAINES, "w", encoding="utf-8") as f:
                json.dump(chaines, f, ensure_ascii=False, indent=1)
            return chaines
    except Exception:
        pass
    try:
        with open(FICHIER_CHAINES, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def taille_lisible(octets):
    """Taille écrite à la française, en Mo comme l'Explorateur : 1 523,4 Mo."""
    texte = f"{octets / 1048576:,.1f}".replace(",", " ").replace(".", ",")
    return f"{texte} Mo"


def duree_lisible(secondes):
    s = int(secondes)
    return f"{s // 3600}h{s // 60 % 60:02d}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d}"


def noter_erreur(*_):
    with open(FICHIER_ERREURS, "a", encoding="utf-8") as f:
        f.write(time.strftime("%d/%m/%Y %H:%M:%S\n") + traceback.format_exc() + "\n")


def garde(fonction):
    """Une erreur dans un clic ou un minuteur est notée dans erreurs.txt, sans arrêter PipTele-multiscreen."""
    def gardee(*a, **k):
        try:
            return fonction(*a, **k)
        except Exception:
            noter_erreur()
    return gardee


def melange(a, b, t):
    """Couleur entre a et b : t = 0 donne a, t = 1 donne b."""
    a, b = QColor(a), QColor(b)
    return QColor(round(a.red() + (b.red() - a.red()) * t), round(a.green() + (b.green() - a.green()) * t),
                  round(a.blue() + (b.blue() - a.blue()) * t), round(a.alpha() + (b.alpha() - a.alpha()) * t))


def police(taille, gras=False, famille="Segoe UI", italique=False):
    f = QFont(famille)
    f.setPointSizeF(taille)
    f.setBold(gras)
    f.setItalic(italique)
    return f


def halo(p, rect, couleur, rayon, largeur, force=70):
    """Halo lumineux autour d'un rectangle arrondi : contours de plus en plus larges et pâles."""
    p.setBrush(Qt.NoBrush)
    for k in range(1, largeur + 1):
        c = QColor(couleur)
        c.setAlpha(round(force * (1 - k / (largeur + 1)) ** 1.6))
        p.setPen(QPen(c, 1))
        p.drawRoundedRect(rect.adjusted(-k, -k, k, k), rayon + k, rayon + k)


def lueur(p, centre, rayon, couleur, force=110):
    """Lueur ronde derrière un signe allumé : couleur au centre, transparente au bord."""
    g = QRadialGradient(centre, rayon)
    c = QColor(couleur)
    c.setAlpha(force)
    g.setColorAt(0, c)
    c = QColor(couleur)
    c.setAlpha(0)
    g.setColorAt(1, c)
    p.setPen(Qt.NoPen)
    p.setBrush(g)
    p.drawEllipse(centre, rayon, rayon)


class PetiteImage:
    """Une petite image (PIP) : son coin de l'image, sa chaîne, son lecteur VLC sans son, sa fenêtre."""

    def __init__(self, coin):
        self.coin = coin
        self.numero = COINS_PIP.index(coin) + 1  # PIP 1, PIP 2, PIP 3 : le numéro suit le coin
        self.bord, self.part = PLACES_AERO[self.numero]  # place en disposition Aéro
        self.incrustee = True  # affichée dans l'image (False : hors de l'image, en Aéro)
        self.index = None
        self.lecteur = None
        self.fenetre = None
        self.indisponible = False
        self.flux_restants = []
        self.debut_flux = 0.0


# Aide du bouton « ? », rédigée en notes de version (demande du 19/11/2026). Éléments :
#   ("texte", t) paragraphe ; ("titre", t) rubrique ; ("puce", t) ligne à puce ;
#   (colonne, signe, styles, texte) : signe à gauche (bouton, geste, touche), explication à droite.
AIDE = (
    ("texte", "Version 1.0 du 2 décembre 2026. PipTele-multiscreen affiche la télévision de la Freebox sur le PC, dans "
     "une fenêtre compacte sans barre de titre, avec une barre de commandes sur sa gauche. Jusqu'à trois autres "
     "chaînes s'affichent en petit (incrustations, ou PIP) ; la chaîne regardée, ou une autre, s'enregistre en "
     "un clic."),
    ("texte", "Conditions : Windows 10 ou 11, et un PC relié au réseau de la Freebox (la liste des chaînes est "
     "lue sur la box)."),
    ("texte", "Taille du texte de ces notes : boutons A− et A+ en haut, Ctrl + molette, ou Ctrl + + et Ctrl + − "
     "(Ctrl + 0 : taille normale). La taille choisie est conservée."),
    ("titre", "Nouveautés de la version 1.0"),
    ("puce", "Nouveau nom : PipTele-multiscreen (anciennement Rv.TV)."),
    ("puce", "Messages (chaîne, volume…) affichés en haut au centre de l'image."),
    ("puce", "Enregistrement depuis une incrustation : la pastille rouge ● de son bandeau enregistre sa chaîne ; "
     "elle devient un ■ qui bat tant que l'enregistrement dure, et qui l'arrête d'un clic."),
    ("puce", "Disposition des incrustations, au choix dans le menu PIP : Incrustée (dans l'image) ou Aéro (hors "
     "de l'image, aimantées aux bords haut, bas et droit de la télévision, qu'elles suivent)."),
    ("puce", "En Aéro, une incrustation se déplace à la souris : elle glisse le long des bords et se colle au plus "
     "proche ; sa place est mémorisée."),
    ("puce", "Plein écran épuré : barre de commandes et menus disparaissent ; seules la fermeture (✕) et la "
     "permutation des incrustations restent possibles. Le clic droit conserve son menu."),
    ("puce", "Redimensionnement par les quatre coins : le haut et le bas de la barre de commandes servent de coins "
     "gauches."),
    ("puce", "Barre de commandes proportionnelle : au-delà de 640 × 360, elle grandit avec la fenêtre, boutons "
     "compris."),
    ("puce", "Indicateurs plus lisibles : punaise jaune lorsque la fenêtre est épinglée, PIP écrit en vert."),
    ("puce", "Notes de version à droite de la télévision, sur toute sa hauteur, avec un texte agrandissable."),
    ("puce", "Style « Studio télé » : noir profond et grands caractères ; la chaîne choisie ressort en relief avec "
     "un halo bleu, les boutons actifs s'allument, les incrustations sont cerclées de vert."),
    ("puce", "Liste des chaînes sans case de recherche : le texte tapé s'affiche en haut de la liste, à la place "
     "de la chaîne en cours."),
    ("puce", "Incrustations multiples : jusqu'à trois chaînes à la fois, chacune identifiée par un bandeau "
     "indiquant son numéro (PIP 1, PIP 2, PIP 3) et sa chaîne."),
    ("puce", "Choix de la chaîne de chaque incrustation : le survol d'une ligne du menu PIP ouvre la liste des "
     "chaînes ; la chaîne retenue s'affiche immédiatement et reste mémorisée pour les sessions suivantes."),
    ("puce", "Permutation en un clic : un clic sur une incrustation la place en plein cadre, avec le son ; l'image "
     "principale prend sa place."),
    ("puce", "Enregistrement à la demande depuis la liste des chaînes : chaque chaîne dispose de son bouton ●, y "
     "compris une chaîne qui n'est pas affichée."),
    ("puce", "Bande d'enregistrement sous l'image : emplacement du fichier, durée écoulée et taille, mis à jour "
     "en temps réel."),
    ("titre", "Améliorations"),
    ("puce", "Pulsation discrète du bouton d'enregistrement pendant la capture."),
    ("puce", "Ouverture de la liste des chaînes du côté où l'écran offre de la place."),
    ("puce", "Liseré bleu autour de la télévision et de sa barre de commandes."),
    ("puce", "Numéro de version discret, en transparence, dans le coin inférieur droit de l'image ; masqué "
     "lorsque PIP 1 y est incrustée."),
    ("puce", "Incrustations vierges au premier lancement : aucune chaîne n'est imposée."),
    ("puce", "Licence de VLC et adresses de son code source jointes à l'installation."),
    ("titre", "Correction"),
    ("puce", "Un clic sur une incrustation était pris en compte deux fois, ce qui annulait la permutation."),
    ("titre", "Barre de commandes"),
    ("etroit", "☰", ("emoji",), "Liste des chaînes. Saisissez un nom ou un numéro pour filtrer ; la liste reste "
     "ouverte pour zapper. Raccourci : L."),
    ("etroit", "📌", ("emoji",), "Épingler : la fenêtre conserve sa position et reste au premier plan ; la "
     "punaise devient jaune. Raccourci : P."),
    ("etroit", ICONE_REDUIRE, ("icone",), "Réduire dans la zone de notification, près de l'horloge ; la lecture "
     "continue. Un clic sur l'icône restaure la fenêtre."),
    ("etroit", "●", ("emoji", "rouge"), "Enregistrer la chaîne affichée : fichier MP4 dans le dossier Vidéos, "
     "qualité HD, sans réencodage. Le bouton devient ■ ; un clic arrête la capture. Un changement de chaîne "
     "n'interrompt pas l'enregistrement. Raccourci : R."),
    ("etroit", ICONE_SON, ("icone",), "Couper ou rétablir le son. Raccourci : M."),
    ("etroit", "PIP", ("pip", "vert"), "Menu des incrustations, au survol : un clic sur PIP 1, PIP 2 ou PIP 3 "
     "l'affiche ou la masque ; le survol d'une ligne ouvre le choix de sa chaîne ; la dernière ligne choisit la "
     "disposition, Incrustée ou Aéro."),
    ("etroit", ICONE_ECHANGER, ("icone",), "Permuter l'image principale et la dernière incrustation utilisée."),
    ("etroit", "?", ("gras",), "Notes de version et aide. Fermeture : ?, ✕ ou Échap."),
    ("etroit", ICONE_ETEINDRE, ("icone",), "Quitter PipTele-multiscreen."),
    ("titre", "Incrustations (PIP)"),
    ("large", "Position", ("touche",), "PIP 1 en bas à droite, PIP 2 en bas à gauche, PIP 3 en haut à droite. "
     "Les incrustations sont muettes."),
    ("large", "Chaînes", ("touche",), "Aucune chaîne imposée : chaque incrustation reste vierge jusqu'au choix "
     "de sa chaîne, depuis le menu PIP (survol de la ligne ou ›). Le choix est mémorisé."),
    ("large", "Disposition", ("touche",), "Dernière ligne du menu PIP. Incrustée : dans l'image. Aéro : hors de "
     "l'image, collées aux bords haut, bas ou droit ; glissées à la souris, elles courent le long des bords et "
     "gardent leur place. Sur un même bord, elles ne se chevauchent pas ; à droite, elles rétrécissent si la "
     "hauteur de la télévision l'exige. Liste des chaînes ouverte à droite : celles du bord droit passent en "
     "haut ou en bas, selon la place sur l'écran, et reviennent à la fermeture de la liste. Sans place sur "
     "l'écran de leur côté (télévision poussée en haut ou en bas de l'écran), elles passent à un autre bord ; "
     "sans place à aucun bord, ou en plein écran, elles repassent dans l'image."),
    ("large", "Clic", ("touche",), "Place l'incrustation en plein cadre, avec le son."),
    ("large", "●", ("touche", "rouge"), "Pastille du bandeau : enregistre la chaîne de l'incrustation ; ■ "
     "arrête. Absente en plein écran."),
    ("large", "Glisser", ("touche",), "Incrustée : déplace la télévision. Aéro : fait glisser l'incrustation "
     "le long des bords."),
    ("large", "✕", ("touche",), "Apparaît au survol d'une incrustation ; ferme celle-ci."),
    ("large", "Plein écran", ("touche",), "Aucune incrustation ne s'ouvre ; celles déjà ouvertes se ferment (✕) "
     "ou se permutent (clic). Le clic droit permet aussi de les fermer une à une."),
    ("titre", "Fenêtre"),
    ("large", "Glisser", ("touche",), "Déplacer la fenêtre, par l'image ou la barre de commandes (sauf si elle "
     "est épinglée)."),
    ("large", "Bords, coins", ("touche",), "Redimensionner par les quatre coins et les bords ; le format 16/9 est "
     "conservé. Coins gauches : haut et bas de la barre de commandes."),
    ("large", "Boutons", ("touche",), "Au-delà de 640 × 360, la barre de commandes et ses boutons grandissent "
     "avec la fenêtre ; sur une petite fenêtre, ils se resserrent."),
    ("large", "Plein écran", ("touche",), "Double-clic sur l'image : l'image occupe tout l'écran, sans barre de "
     "commandes ni menus. Double-clic ou Échap pour en sortir et tout retrouver."),
    ("titre", "Enregistrement"),
    ("large", "Bouton ●", ("touche",), "Enregistre la chaîne affichée ; ■ arrête."),
    ("large", "Liste", ("touche",), "Le ● placé à droite de chaque chaîne lance son enregistrement ; le ■ "
     "l'arrête."),
    ("large", "Incrustation", ("touche",), "Le ● de son bandeau enregistre sa chaîne ; le ■ l'arrête."),
    ("large", "Règle", ("touche",), "Un enregistrement à la fois : en lancer un nouveau arrête le précédent, dont "
     "le fichier est conservé."),
    ("large", "Qualité", ("touche",), "HD de préférence ; si la Freebox la refuse, le meilleur flux suivant."),
    ("large", "Fichier", ("touche",), "Dossier Vidéos, nommé « PipTele-multiscreen date heure - chaîne.mp4 ». Un "
     "enregistrement resté vide (flux non reçu) est supprimé."),
    # marche à suivre pour un débutant (demande du 02/12/2026, après un blocage constaté sur un PC)
    ("titre", "Si Windows bloque l'enregistrement"),
    ("texte", "Sur certains ordinateurs, Windows protège le dossier Vidéos contre les programmes qu'il ne connaît "
     "pas encore (protection « Accès contrôlé aux dossiers », prévue contre les virus qui prennent les fichiers en "
     "otage). Au premier enregistrement, PipTele-multiscreen affiche alors « Windows bloque l'enregistrement dans "
     "Vidéos », et Windows peut montrer une alerte « Modification non autorisée bloquée »."),
    ("texte", "Pas d'inquiétude : ce n'est ni un virus ni une panne, et rien n'a été abîmé. Windows demande "
     "seulement votre accord. Il suffit d'autoriser PipTele-multiscreen une fois pour toutes, en quelques clics :"),
    ("large", "Étape 1", ("touche",), "Ouvrez le menu Démarrer, tapez Sécurité Windows, puis ouvrez "
     "l'application Sécurité Windows."),
    ("large", "Étape 2", ("touche",), "Cliquez sur « Protection contre les virus et menaces »."),
    ("large", "Étape 3", ("touche",), "Descendez jusqu'à « Protection contre les ransomware » et cliquez sur "
     "« Gérer la protection contre les ransomware »."),
    ("large", "Étape 4", ("touche",), "Cliquez sur « Autoriser une application via l'Accès contrôlé aux "
     "dossiers ». Windows demande s'il peut apporter des modifications : répondez Oui."),
    ("large", "Étape 5", ("touche",), "Cliquez sur « Ajouter une application autorisée », puis sur "
     "« Applications récemment bloquées »."),
    ("large", "Étape 6", ("touche",), "Dans la liste, repérez pythonw.exe : son emplacement contient le mot "
     "PipTele-multiscreen. Cliquez sur le + à sa droite."),
    ("large", "Étape 7", ("touche",), "Fermez Sécurité Windows et relancez l'enregistrement avec ● : il "
     "fonctionne. La protection reste active pour tous les autres programmes."),
    ("texte", "Si pythonw.exe n'apparaît pas à l'étape 6 : choisissez plutôt « Parcourir toutes les "
     "applications », tapez %LOCALAPPDATA%\\Programs\\PipTele-multiscreen\\python dans la barre d'adresse en haut de la "
     "fenêtre, appuyez sur Entrée, puis ouvrez pythonw.exe."),
    ("titre", "Qualité d'image"),
    ("large", "Clic droit", ("touche",), "Menu Qualité : auto, HD, standard ou bas débit. Si la Freebox refuse le "
     "flux choisi, le suivant est essayé automatiquement."),
    ("titre", "Souris"),
    ("large", "Double-clic", ("touche",), "Plein écran ; double-clic ou Échap pour en sortir."),
    ("large", "Molette", ("touche",), "Volume ; un clic sur la molette coupe le son. Dans ces notes : défilement, "
     "et Ctrl + molette pour la taille du texte."),
    ("large", "Clic droit", ("touche",), "Menu contextuel : chaînes, qualité, plein écran, son, enregistrement, "
     "incrustations, réduction, fermeture."),
    ("titre", "Raccourcis clavier"),
    ("large", "↑  ↓", ("touche",), "Chaîne suivante, chaîne précédente."),
    ("large", "Chiffres", ("touche",), "Accès direct par numéro : 1 puis 4 pour CNews."),
    ("large", "+  −", ("touche",), "Volume."),
    ("large", "M", ("touche",), "Couper ou rétablir le son."),
    ("large", "L", ("touche",), "Liste des chaînes."),
    ("large", "P", ("touche",), "Épingler ou libérer la fenêtre."),
    ("large", "R", ("touche",), "Démarrer ou arrêter l'enregistrement de la chaîne affichée."),
    ("large", "F", ("touche",), "Plein écran."),
    ("large", "Échap", ("touche",), "Quitter le plein écran, fermer la liste, le menu ou l'aide."),
    ("large", "Ctrl + +  −", ("touche",), "Dans ces notes : agrandir ou réduire le texte ; Ctrl + 0, taille "
     "normale."),
    ("titre", "Réglages conservés"),
    ("puce", "Position et taille de la fenêtre, volume, dernière chaîne, qualité, épinglage, chaînes et places des "
     "incrustations, disposition, taille du texte de ces notes."),
    ("titre", "Composants"),
    ("puce", "VLC 3.0.21 (VideoLAN) pour l'image et le son ; Qt 6 (PySide6) pour l'affichage ; Python 3.15."),
    ("puce", "Licence et code source de VLC : fichier « VLC - licence et code source.txt » du dossier "
     "d'installation. Licences des autres composants : fichier « Licences des composants.txt »."),
    ("titre", "Auteur et licence"),
    ("puce", "Développé par Hervé Magnien. Contact : herve.magnien@gmail.com."),
    ("puce", "Logiciel libre et gratuit, sous licence GNU GPL version 3 ou ultérieure : vous pouvez l'utiliser, "
     "l'étudier, le modifier et le redistribuer, en gardant le nom de l'auteur et cette licence. Il est fourni "
     "sans aucune garantie. Texte complet : fichier LICENSE.txt du dossier d'installation."),
    ("puce", "Code source et dernières versions : https://github.com/RVMAG/PipTele-multiscreen"),
)


ZOOM_AIDE = (0.8, 2.0)  # taille du texte des notes de version : de 80 % à 200 % (demande du 02/12/2026)


def aide_html(s, zoom=1.0):
    """Les notes de version en HTML : deux colonnes (signe, explication) alignées ; `zoom` agrandit tout le
    texte et ses colonnes (boutons A− A+, Ctrl + molette)."""
    def pt(taille):
        return f"{taille * zoom:.1f}pt"

    styles = {"emoji": f"font-family:'Segoe UI Emoji'; font-size:{pt(12)};",
              "icone": f"font-family:'Segoe MDL2 Assets'; font-size:{pt(12)};",
              "pip": f"font-size:{pt(8)}; font-weight:bold;", "gras": f"font-size:{pt(12)}; font-weight:bold;",
              "touche": "font-weight:bold;", "rouge": f"color:{ROUGE};", "vert": f"color:{VERT};"}
    morceaux = []
    for element in AIDE:
        genre = element[0]
        if genre == "texte":
            morceaux.append(f'<p style="color:#b8c2d6; margin:4px 0 2px 0;">{html.escape(element[1])}</p>')
        elif genre == "titre":
            morceaux.append(f'<p style="color:#7fb3ff; font-size:{pt(10.5)}; font-weight:bold; '
                            f'margin:14px 0 4px 0;">{html.escape(element[1])}</p>')
        else:
            if genre == "puce":
                largeur, signe, style, texte = round(16 * s * zoom), "•", styles["vert"], element[1]
            else:
                colonne, signe, genres, texte = element
                largeur = round((40 if colonne == "etroit" else 84) * s * zoom)
                style = "".join(styles[g] for g in genres)
            morceaux.append(
                f'<table cellspacing="0" cellpadding="0" style="margin:2px 0 3px 0;"><tr>'
                f'<td width="{largeur}" valign="top"><span style="{style}">{html.escape(signe)}</span></td>'
                f'<td valign="top">{html.escape(texte)}</td></tr></table>')
    return (f'<div style="font-family:\'Segoe UI\'; font-size:{pt(9)}; color:#e6e6e6;">'
            + "".join(morceaux) + "</div>")


STYLE_DEFILEMENT = """
QScrollBar:vertical {{ background: transparent; width: {l}px; margin: 2px 1px 2px 0; }}
QScrollBar::handle:vertical {{ background: #e74c3c; border-radius: {r}px; min-height: 28px; }}
QScrollBar::handle:vertical:hover {{ background: #ff6b5b; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
"""

STYLE_SAISIE = """
QLineEdit {{ background: #11151d; border: 1px solid #1c212b;
            border-radius: {r}px; padding: {py}px {px}px; color: white; font: 10.5pt 'Segoe UI';
            selection-background-color: #2f80ed; }}
QLineEdit:focus {{ border: 1px solid #2ecc71; }}
"""

STYLE_MENU = """
QMenu {{ background: #0a0d12; border: 1px solid #1c212b; padding: {p}px; color: #c9ced8; font: 10pt 'Segoe UI'; }}
QMenu::item {{ padding: {iy}px {ixd}px {iy}px {ixg}px; border-radius: {ri}px; background: transparent;
              border: 1px solid transparent; }}
QMenu::item:selected {{ background: #0e1626; border: 1px solid #4c8dff; color: white; }}
QMenu::item:disabled {{ color: #5d6573; }}
QMenu::separator {{ height: 1px; background: #1c212b; margin: {p}px {ixg}px; }}
QMenu::indicator {{ width: {ind}px; height: {ind}px; left: {p}px; }}
QMenu::right-arrow {{ width: {ind}px; height: {ind}px; }}
"""


def style_etiquette(couleur, taille, gras=False):
    return (f"QLabel {{ color: {couleur}; background: transparent; font: {'bold ' if gras else ''}{taille}pt "
            f"'Segoe UI'; }}")


# --- Fenêtres du style « Studio télé » ----------------------------------------------
class Carte(QWidget):
    """Fenêtre annexe : sans bord, rattachée à la télé (toujours au-dessus d'elle), fond noir profond en léger
    dégradé, petits coins arrondis et fin contour tracés par Windows 11. focus : elle prend le clavier."""

    def __init__(self, app, focus=False, arrondi=True):
        drapeaux = Qt.Tool | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint
        if not focus:
            drapeaux |= Qt.WindowDoesNotAcceptFocus
        super().__init__(app.tele, drapeaux)
        self.app = app
        self.cotes_bleus = ()  # liseré bleu sur ces côtés (languette : prolonge celui de la télé)
        self.setAttribute(Qt.WA_ShowWithoutActivating, not focus)
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        if arrondi:
            arrondir(self, COINS_PETITS, bordure=BORD_CARTE)
        else:
            arrondir(self, COINS_CARRES)

    def paintEvent(self, _):
        p = QPainter(self)
        fond = QLinearGradient(0, 0, 0, self.height())
        fond.setColorAt(0, NOIR_HAUT)
        fond.setColorAt(min(1.0, 160 * self.app.echelle / max(1, self.height())), NOIR)
        p.fillRect(self.rect(), fond)
        p.setRenderHint(QPainter.Antialiasing)
        if self.cotes_bleus:
            p.setRenderHint(QPainter.Antialiasing, False)
            p.setPen(QPen(QColor(BLEU), 1))
            l, h = self.width() - 1, self.height() - 1
            traits = {"haut": (0, 0, l, 0), "bas": (0, h, l, h), "gauche": (0, 0, 0, h), "droite": (l, 0, l, h)}
            for cote in self.cotes_bleus:
                p.drawLine(*traits[cote])
            p.setRenderHint(QPainter.Antialiasing)
        self.peindre(p)

    def peindre(self, p):
        pass


class MenuStudio(QMenu):
    """Menu contextuel noir ; la ligne survolée est cerclée de bleu, comme la chaîne choisie."""

    def __init__(self, app, titre="", parent=None):
        super().__init__(titre, parent)
        s = app.echelle
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        self.setStyleSheet(STYLE_MENU.format(p=round(5 * s), iy=round(5 * s), ixg=round(26 * s),
                                             ixd=round(26 * s), ri=round(5 * s), ind=round(12 * s)))

    def showEvent(self, e):
        arrondir(self, COINS_PETITS, bordure=BORD_CARTE)
        super().showEvent(e)


# --- liste des chaînes -------------------------------------------------------------
class ModeleChaines(QAbstractListModel):
    def __init__(self):
        super().__init__()
        self.lignes = []  # (index de la chaîne, numéro, nom)

    def rowCount(self, parent=QModelIndex()):
        return 0 if parent.isValid() else len(self.lignes)

    def data(self, index, role=Qt.DisplayRole):
        if role == Qt.DisplayRole and index.isValid():
            _, numero, nom = self.lignes[index.row()]
            return f"{numero} {nom}"
        return None

    def remplir(self, lignes):
        self.beginResetModel()
        self.lignes = lignes
        self.endResetModel()


class DessinChaine(QStyledItemDelegate):
    """Une ligne : numéro dans sa pastille, nom, ● à droite. La chaîne choisie ressort : fond bleu nuit, contour
    bleu vif et halo, nom en gras blanc, pastille bleue ; survol : fond à peine éclairé, nom plus clair."""

    def __init__(self, liste):
        super().__init__(liste)
        self.liste = liste

    def sizeHint(self, option, index):
        return QSize(10, self.liste.hauteur_ligne)

    def paint(self, p, option, index):
        L, s = self.liste, self.liste.echelle
        r = QRectF(option.rect)
        rangee = index.row()
        i, numero, nom = L.modele.lignes[rangee]
        choisie = bool(option.state & QStyle.State_Selected)
        survolee = rangee == L.ligne_survolee
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        # le fond laisse autour de lui la place du halo, qui reste ainsi dans la ligne
        fond = r.adjusted(6 * s, 4 * s, -4 * s, -4 * s)
        if choisie:
            halo(p, fond, BLEU_VIF, 5 * s, round(4 * s))
            p.setPen(QPen(BLEU_VIF, 1.5 * s))
            p.setBrush(SELECTION_FOND)
            p.drawRoundedRect(fond, 5 * s, 5 * s)
        elif survolee:
            p.setPen(Qt.NoPen)
            p.setBrush(SURVOL)
            p.drawRoundedRect(fond, 5 * s, 5 * s)
        hp = min(fond.height() - 6 * s, 18 * s)
        puce = QRectF(fond.x() + 6 * s, fond.center().y() - hp / 2, 32 * s, hp)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(BLEU) if choisie else PUCE)
        p.drawRoundedRect(puce, 4 * s, 4 * s)
        p.setFont(L.police_numero)
        p.setPen(QColor("white") if choisie else QColor("#8e97a6"))
        p.drawText(puce, Qt.AlignCenter, str(numero))
        x_nom = puce.right() + 9 * s
        largeur = r.right() - x_nom - (L.largeur_enr if L.avec_enr else 10 * s)
        f = L.police_choisie if choisie else L.police
        p.setFont(f)
        p.setPen(QColor("white") if choisie else QColor("#e2e6ee") if survolee else QColor("#a9b0bc"))
        texte = QFontMetrics(f).elidedText(nom, Qt.ElideRight, int(largeur))
        p.drawText(QRectF(x_nom, r.y(), largeur, r.height()), Qt.AlignLeft | Qt.AlignVCenter, texte)
        if L.avec_enr:
            app = L.app
            en_cours = app.enregistreur is not None and app.chaine_enr is app.chaines[i]
            zone = QRectF(r.right() - L.largeur_enr, r.y(), L.largeur_enr, r.height())
            if en_cours:  # ■ allumé en face de la chaîne qui s'enregistre
                lueur(p, zone.center(), 9 * s, ROUGE_VIF, 120)
                p.setPen(QColor(ROUGE_VIF))
                signe = "■"
            else:
                survole = survolee and L.enr_survole
                if survole:
                    lueur(p, zone.center(), 9 * s, ROUGE_VIF, 90)
                p.setPen(QColor(ROUGE_VIF) if survole else QColor(ROUGE))
                signe = "●"
            p.setFont(L.police_enr)
            p.drawText(zone, Qt.AlignCenter, signe)
        p.restore()


class ListeChaines(QListView):
    """Liste des chaînes. avec_enr : colonne ● à droite (enregistrer cette chaîne)."""

    def __init__(self, app, avec_enr):
        super().__init__()
        s = self.echelle = app.echelle
        self.app = app
        self.avec_enr = avec_enr
        self.modele = ModeleChaines()
        self.setModel(self.modele)
        self.setItemDelegate(DessinChaine(self))
        self.hauteur_ligne = round(32 * s)
        self.police = police(10.5)
        self.police_choisie = police(10.5, gras=True)
        self.police_numero = police(8, gras=True)
        self.police_enr = police(9, famille="Segoe UI Emoji")
        self.largeur_enr = round(28 * s)
        self.ligne_survolee = None
        self.enr_survole = False
        self.au_clic = None  # fonction(rangée)
        self.au_clic_enr = None  # fonction(rangée)
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)
        self.setUniformItemSizes(True)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setFocusPolicy(Qt.NoFocus)  # le clavier reste à la fenêtre qui la porte (recherche)
        self.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.verticalScrollBar().setSingleStep(self.hauteur_ligne)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setFrameShape(QFrame.NoFrame)
        self.viewport().setAutoFillBackground(False)
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("QListView { background: transparent; border: none; outline: 0; }"
                           + STYLE_DEFILEMENT.format(l=round(8 * s), r=round(3 * s)))

    def remplir(self, lignes):
        self.ligne_survolee = None
        self.modele.remplir(lignes)

    def rangee_choisie(self):
        idx = self.currentIndex()
        return idx.row() if idx.isValid() and self.selectionModel().isSelected(idx) else None

    def choisir(self, rangee, centrer=True):
        idx = self.modele.index(rangee)
        self.setCurrentIndex(idx)
        self.scrollTo(idx, QAbstractItemView.PositionAtCenter if centrer else QAbstractItemView.EnsureVisible)

    def survol(self, pos):
        idx = self.indexAt(pos) if pos is not None else QModelIndex()
        rangee = idx.row() if idx.isValid() else None
        enr = self.avec_enr and rangee is not None and pos.x() >= self.viewport().width() - self.largeur_enr
        if (rangee, enr) != (self.ligne_survolee, self.enr_survole):
            self.ligne_survolee, self.enr_survole = rangee, enr
            self.viewport().update()

    def mouseMoveEvent(self, e):
        self.survol(e.position().toPoint())

    def leaveEvent(self, e):
        self.survol(None)
        super().leaveEvent(e)

    def mousePressEvent(self, e):
        pass  # le choix se fait au relâchement

    def mouseDoubleClickEvent(self, e):
        pass

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.LeftButton:
            return
        pos = e.position().toPoint()
        idx = self.indexAt(pos)
        if not idx.isValid():
            return
        if self.avec_enr and pos.x() >= self.viewport().width() - self.largeur_enr:
            if self.au_clic_enr:
                garde(self.au_clic_enr)(idx.row())
            return
        self.setCurrentIndex(idx)
        if self.au_clic:
            garde(self.au_clic)(idx.row())


class SaisieFiltre(QLineEdit):
    """Case de saisie en pastille noire ; flèches, Entrée et Échap renvoyés à la fenêtre qui la porte."""

    def __init__(self, app, texte_vide, touches):
        super().__init__()
        s = app.echelle
        self.touches = touches  # {touche Qt: fonction}
        self.setPlaceholderText(texte_vide)
        self.setStyleSheet(STYLE_SAISIE.format(r=round(15 * s), py=round(4 * s), px=round(12 * s)))
        pal = self.palette()
        pal.setColor(QPalette.PlaceholderText, QColor(160, 172, 198))
        self.setPalette(pal)

    def keyPressEvent(self, e):
        fonction = self.touches.get(e.key())
        if fonction is not None:
            garde(fonction)()
            return
        super().keyPressEvent(e)


class EnTete(QWidget):
    """En-tête de la liste : « ● EN DIRECT » en rouge (qualité à droite), puis la chaîne regardée en grand.
    Pendant une recherche : « RECHERCHE » en vert, puis le texte tapé (demande du 19/11/2026 : plus de case
    de recherche, elle prenait de la place)."""

    def __init__(self, app):
        super().__init__()
        self.app = app
        s = app.echelle
        self.setFixedHeight(round(50 * s))
        self.police_petite = police(7.5, gras=True)
        self.police_petite.setLetterSpacing(QFont.AbsoluteSpacing, 0.8 * s)
        self.police_grande = police(14, gras=True)
        self.police_qualite = police(7.5)

    def paintEvent(self, _):
        app, s = self.app, self.app.echelle
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        l = self.width()
        x = 6 * s
        haut = QRectF(x, 2 * s, l - x - 8 * s, 16 * s)
        if app.filtre_liste:
            couleur, etiquette, droite = QColor(VERT), "RECHERCHE", ""
            grand = app.filtre_liste + "_"
        else:
            couleur, etiquette = QColor(ROUGE_VIF), "EN DIRECT"
            c = app.chaines[app.index] if app.chaines else None
            grand = f"{c['numero']}  {c['nom']}" if c else ""
            droite = app.qualite_en_cours
        # point allumé, puis l'étiquette en petites capitales espacées
        centre = QPointF(haut.x() + 4 * s, haut.center().y())
        lueur(p, centre, 7 * s, couleur, 140)
        p.setBrush(couleur)
        p.drawEllipse(centre, 3.2 * s, 3.2 * s)
        p.setFont(self.police_petite)
        p.setPen(couleur)
        p.drawText(haut.adjusted(13 * s, 0, 0, 0), Qt.AlignLeft | Qt.AlignVCenter, etiquette)
        if droite:
            p.setFont(self.police_qualite)
            p.setPen(QColor("#6f7886"))
            p.drawText(haut, Qt.AlignRight | Qt.AlignVCenter, droite)
        bas = QRectF(x, haut.bottom() + 1 * s, l - x - 8 * s, self.height() - haut.bottom() - 2 * s)
        p.setFont(self.police_grande)
        p.setPen(QColor("white"))
        p.drawText(bas, Qt.AlignLeft | Qt.AlignVCenter,
                   QFontMetrics(self.police_grande).elidedText(grand, Qt.ElideRight, int(bas.width())))


class Panneau(Carte):
    """Liste des chaînes, à côté de la télé (demande du 16/11/2026). Pas de case de recherche : ce qu'on
    tape s'écrit dans l'en-tête et trie la liste (demande du 19/11/2026)."""

    def __init__(self, app):
        super().__init__(app, focus=True)
        s = app.echelle
        self.setFocusPolicy(Qt.StrongFocus)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(round(8 * s), round(10 * s), round(4 * s), round(6 * s))
        lay.setSpacing(round(6 * s))
        self.en_tete = EnTete(app)
        self.liste = ListeChaines(app, avec_enr=True)
        self.liste.au_clic = lambda rangee: app.choisir_dans_liste()
        self.liste.au_clic_enr = lambda rangee: app.enregistrer_chaine(app.visibles[rangee])
        version = QLabel(VERSION)  # nom et version en tout petit, au pied de la liste (demande du 19/11/2026)
        version.setStyleSheet(style_etiquette("#4f5663", 7))
        version.setAlignment(Qt.AlignRight)
        lay.addWidget(self.en_tete)
        lay.addWidget(self.liste, 1)
        lay.addWidget(version)

    def keyPressEvent(self, e):
        app, k, texte = self.app, e.key(), e.text()
        if k == Qt.Key_Escape:
            app.cacher_liste()
            app.reprendre_la_main()
        elif k == Qt.Key_Down:
            app.deplacer_selection(1)
        elif k == Qt.Key_Up:
            app.deplacer_selection(-1)
        elif k in (Qt.Key_Return, Qt.Key_Enter):
            app.choisir_dans_liste(premiere=True)
        elif k == Qt.Key_Backspace:
            if app.filtre_liste:
                app.changer_filtre(app.filtre_liste[:-1])
        elif texte and texte.isprintable() and not e.modifiers() & Qt.ControlModifier:
            if app.filtre_liste or not texte.isspace():  # pas d'espace en tête
                app.changer_filtre(app.filtre_liste + texte)


class Volet(Carte):
    """Menu du bouton PIP : trois lignes PIP 1, PIP 2, PIP 3 (demande du 19/11/2026), puis la ligne
    « Disposition : Incrustée / Aéro » (demande du 02/12/2026)."""

    def __init__(self, app):
        super().__init__(app)
        s = app.echelle
        self.hauteur_ligne = round(30 * s)
        self.marge = round(5 * s)
        self.largeur_fleche = round(28 * s)
        self.disposition_survolee = None
        self.setMouseTracking(True)
        self.resize(round(256 * s), LIGNE_DISPOSITION * self.hauteur_ligne + 2 * self.marge)

    def ligne_a(self, y):
        n = int((y - self.marge) // self.hauteur_ligne) + 1
        return n if 1 <= n <= LIGNE_DISPOSITION else None

    def zones_disposition(self):
        """Ligne du bas : le mot « Disposition », puis une pastille par disposition."""
        s = self.app.echelle
        y = self.marge + (LIGNE_DISPOSITION - 1) * self.hauteur_ligne
        etiquette = QRectF(self.marge + 6 * s, y, 72 * s, self.hauteur_ligne)
        gauche, droite = etiquette.right() + 4 * s, self.width() - self.marge - 6 * s
        largeur = (droite - gauche - 4 * s) / len(DISPOSITIONS_PIP)
        pastilles = {d: QRectF(gauche + i * (largeur + 4 * s), y + 6 * s, largeur, self.hauteur_ligne - 12 * s)
                     for i, d in enumerate(DISPOSITIONS_PIP)}
        return etiquette, pastilles

    def disposition_a(self, x):
        _, pastilles = self.zones_disposition()
        return next((d for d, r in pastilles.items() if r.left() <= x <= r.right()), None)

    def mouseMoveEvent(self, e):
        n = self.ligne_a(e.position().y())
        survolee = self.disposition_a(e.position().x()) if n == LIGNE_DISPOSITION else None
        if survolee != self.disposition_survolee:
            self.disposition_survolee = survolee
            self.update()
        if n is not None and n != LIGNE_DISPOSITION:
            garde(self.app.survoler_ligne_volet)(n)

    def leaveEvent(self, e):
        if self.disposition_survolee is not None:
            self.disposition_survolee = None
            self.update()

    def mousePressEvent(self, e):
        n = self.ligne_a(e.position().y())
        if n is None or e.button() != Qt.LeftButton:
            return
        if n == LIGNE_DISPOSITION:
            disposition = self.disposition_a(e.position().x())
            if disposition is not None:
                garde(self.app.choisir_disposition)(disposition)
            return
        if e.position().x() >= self.width() - self.largeur_fleche:  # › : sa liste tout de suite
            garde(self.app.montrer_cascade)(n)
        else:
            garde(self.app.basculer_un_pip)(n)

    def peindre(self, p):
        app, s = self.app, self.app.echelle
        if not app.chaines:
            return
        for n in range(1, len(COINS_PIP) + 1):
            y = self.marge + (n - 1) * self.hauteur_ligne
            ligne = QRectF(self.marge, y, self.width() - 2 * self.marge, self.hauteur_ligne)
            survolee = n == app.ligne_survolee
            if survolee:
                p.setPen(Qt.NoPen)
                p.setBrush(SURVOL)
                p.drawRoundedRect(ligne.adjusted(0, 1, 0, -1), 5 * s, 5 * s)
            petite = app.pip_numero(n)
            choisie = app.chaine_pip_choisie(n)
            # pastille « PIP n » : verte et allumée si ouverte, sombre sinon
            badge = QRectF(ligne.x() + 6 * s, y + 7 * s, 44 * s, self.hauteur_ligne - 14 * s)
            if petite:
                halo(p, badge, VERT, 4 * s, round(3 * s), 90)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(VERT) if petite else PUCE)
            p.drawRoundedRect(badge, 4 * s, 4 * s)
            p.setFont(police(8, gras=True))
            p.setPen(QColor("#06210f") if petite else QColor("#8e97a6"))
            p.drawText(badge, Qt.AlignCenter, f"PIP {n}")
            zone_texte = QRectF(badge.right() + 10 * s, y, ligne.right() - badge.right() - 10 * s - 2 * self.largeur_fleche,
                                self.hauteur_ligne)
            if petite is not None:
                c = app.chaines[petite.index]
                texte, couleur, signe, f = f"{c['numero']}  {c['nom']}", QColor(TEXTE), "✕", police(9.5)
            elif choisie is None:  # vierge : rien d'imposé
                texte, couleur, signe, f = "choisir une chaîne…", QColor(GRIS), "", police(9.5, italique=True)
            else:
                c = app.chaines[choisie]
                texte, couleur, signe, f = f"{c['numero']}  {c['nom']}", QColor(GRIS), "+", police(9.5)
            p.setFont(f)
            p.setPen(couleur)
            p.drawText(zone_texte, Qt.AlignLeft | Qt.AlignVCenter,
                       QFontMetrics(f).elidedText(texte, Qt.ElideRight, int(zone_texte.width())))
            p.setFont(police(9.5, gras=True))
            p.setPen(QColor("#a8b0c0"))
            p.drawText(QRectF(ligne.right() - 2 * self.largeur_fleche, y, self.largeur_fleche, self.hauteur_ligne),
                       Qt.AlignCenter, signe)
            p.setFont(police(12, gras=True))
            p.setPen(QColor("white") if survolee else QColor(GRIS))
            p.drawText(QRectF(ligne.right() - self.largeur_fleche, y, self.largeur_fleche, self.hauteur_ligne),
                       Qt.AlignCenter, "›")
        # ligne du bas : Disposition, pastille verte sur celle en vigueur
        etiquette, pastilles = self.zones_disposition()
        p.setPen(QPen(QColor("#161a22"), 1))
        p.drawLine(QPointF(self.marge + 6 * s, etiquette.top()), QPointF(self.width() - self.marge - 6 * s,
                                                                          etiquette.top()))
        p.setFont(police(8.5))
        p.setPen(QColor(GRIS))
        p.drawText(etiquette, Qt.AlignLeft | Qt.AlignVCenter, "Disposition")
        en_vigueur = app.disposition_pip()
        for d, r in pastilles.items():
            choisie = d == en_vigueur
            if choisie:
                halo(p, r, VERT, 4 * s, round(3 * s), 90)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(VERT) if choisie else PUCE)
            p.drawRoundedRect(r, 4 * s, 4 * s)
            if d == self.disposition_survolee and not choisie:
                p.setBrush(SURVOL)
                p.drawRoundedRect(r, 4 * s, 4 * s)
            p.setFont(police(8.5, gras=True))
            p.setPen(QColor("#06210f") if choisie else QColor("white") if d == self.disposition_survolee
                     else QColor("#8e97a6"))
            p.drawText(r, Qt.AlignCenter, NOMS_DISPOSITIONS[d])


class Cascade(Carte):
    """Liste des chaînes d'un PIP, ouverte à côté de sa ligne du menu PIP (demande du 19/11/2026)."""

    def __init__(self, app):
        super().__init__(app, focus=True)
        s = app.echelle
        lay = QVBoxLayout(self)
        lay.setContentsMargins(round(8 * s), round(9 * s), round(5 * s), round(6 * s))
        lay.setSpacing(round(6 * s))
        self.titre = QLabel()
        self.titre.setStyleSheet(style_etiquette(VERT_CLAIR, 9.5, gras=True))
        self.titre.setContentsMargins(round(4 * s), 0, 0, 0)
        self.entree = SaisieFiltre(app, "Rechercher", {
            Qt.Key_Return: lambda: app.choisir_cascade(premiere=True),
            Qt.Key_Enter: lambda: app.choisir_cascade(premiere=True),
            Qt.Key_Escape: app.fermer_volet_pip,
            Qt.Key_Down: lambda: app.deplacer_cascade(1), Qt.Key_Up: lambda: app.deplacer_cascade(-1)})
        self.liste = ListeChaines(app, avec_enr=False)
        self.liste.au_clic = lambda rangee: app.choisir_cascade()
        lay.addWidget(self.titre)
        lay.addWidget(self.entree)
        lay.addWidget(self.liste, 1)
        self.entree.textChanged.connect(garde(lambda _t: app.remplir_cascade()))

    def enterEvent(self, e):
        self.app.annuler_minuteur("cascade")  # arrivée sur la liste : elle reste

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.app.fermer_volet_pip()


class TexteAide(QTextBrowser):
    """Texte des notes de version : Ctrl + molette, Ctrl + + et Ctrl + − changent la taille du texte,
    Ctrl + 0 la remet ; la molette seule fait défiler (demande du 02/12/2026)."""

    def __init__(self, app):
        super().__init__()
        self.app = app

    def wheelEvent(self, e):
        if e.modifiers() & Qt.ControlModifier:
            d = e.angleDelta().y()
            if d:
                garde(self.app.zoomer_aide)(1 if d > 0 else -1)
            e.accept()
            return
        super().wheelEvent(e)

    def keyPressEvent(self, e):
        k = e.key()
        if e.modifiers() & Qt.ControlModifier and k in (Qt.Key_Plus, Qt.Key_Equal, Qt.Key_Minus, Qt.Key_0):
            garde(self.app.zoomer_aide)(-1 if k == Qt.Key_Minus else 0 if k == Qt.Key_0 else 1)
            return
        if k == Qt.Key_Escape:
            garde(self.app.basculer_aide)()
            return
        super().keyPressEvent(e)


class BoutonTexte(QWidget):
    """Petit bouton à texte (A−, A+) : pastille sombre, éclairée au survol."""

    def __init__(self, texte, fonction, largeur, hauteur):
        super().__init__()
        self.texte, self.fonction, self.survole = texte, fonction, False
        self.setFixedSize(largeur, hauteur)
        self.setCursor(Qt.PointingHandCursor)

    def enterEvent(self, e):
        self.survole = True
        self.update()

    def leaveEvent(self, e):
        self.survole = False
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            QTimer.singleShot(0, garde(self.fonction))

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        p.setPen(Qt.NoPen)
        p.setBrush(PUCE)
        p.drawRoundedRect(r, r.height() / 2, r.height() / 2)
        if self.survole:
            p.setBrush(QColor(255, 255, 255, 30))
            p.drawRoundedRect(r, r.height() / 2, r.height() / 2)
        p.setPen(QColor("white") if self.survole else QColor("#c8cedb"))
        p.setFont(police(9, gras=True))
        p.drawText(r, Qt.AlignCenter, self.texte)


class FenetreAide(Carte):
    """Notes de version et aide du bouton « ? » (demande du 19/11/2026) ; à droite de la télé, sur toute sa
    hauteur, texte agrandissable par A− A+ ou Ctrl + molette (demande du 02/12/2026)."""

    def __init__(self, app):
        super().__init__(app, focus=True)
        s = app.echelle
        lay = QVBoxLayout(self)
        lay.setContentsMargins(round(14 * s), round(10 * s), round(8 * s), round(10 * s))
        lay.setSpacing(round(6 * s))
        haut = QHBoxLayout()
        haut.setSpacing(round(4 * s))
        titre = QLabel(f"{VERSION}  ·  Notes de version")
        titre.setStyleSheet(style_etiquette(DORE, 11, gras=True))
        moins = BoutonTexte("A−", lambda: app.zoomer_aide(-1), round(34 * s), round(24 * s))
        plus = BoutonTexte("A+", lambda: app.zoomer_aide(1), round(34 * s), round(24 * s))
        croix = BoutonCroix(app, self.app.basculer_aide, round(26 * s))
        haut.addWidget(titre, 1)
        haut.addWidget(moins)
        haut.addWidget(plus)
        haut.addSpacing(round(6 * s))
        haut.addWidget(croix)
        self.texte = TexteAide(app)
        self.texte.setOpenLinks(False)
        self.texte.setFrameShape(QFrame.NoFrame)
        self.texte.viewport().setAutoFillBackground(False)
        self.texte.setStyleSheet("QTextBrowser { background: transparent; border: none; }"
                                 + STYLE_DEFILEMENT.format(l=round(8 * s), r=round(3 * s)))
        self.remplir()
        lay.addLayout(haut)
        lay.addWidget(self.texte, 1)

    def remplir(self):
        """(Ré)écrit les notes à la taille de texte choisie, en gardant l'endroit lu."""
        barre = self.texte.verticalScrollBar()
        lu = barre.value() / barre.maximum() if barre.maximum() else 0.0
        self.texte.setHtml(aide_html(self.app.echelle, self.app.zoom_aide()))
        barre.setValue(round(lu * barre.maximum()))

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.app.basculer_aide()


class BoutonCroix(QWidget):
    """✕ rond : gris, rouge au survol."""

    def __init__(self, app, fonction, taille):
        super().__init__()
        self.fonction = fonction
        self.survole = False
        self.setFixedSize(taille, taille)
        self.setCursor(Qt.PointingHandCursor)

    def enterEvent(self, e):
        self.survole = True
        self.update()

    def leaveEvent(self, e):
        self.survole = False
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            QTimer.singleShot(0, garde(self.fonction))  # après le clic : la fenêtre peut disparaître

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        p.setPen(Qt.NoPen)
        p.setBrush(SURVOL_ROUGE if self.survole else PUCE)
        p.drawEllipse(r)
        p.setPen(QColor("white") if self.survole else QColor("#c8cedb"))
        p.setFont(police(8, gras=True))
        p.drawText(r, Qt.AlignCenter, "✕")


class BoutonEnrPip(QWidget):
    """● rouge dans le bandeau d'une petite image : enregistre sa chaîne ; ■ tant qu'elle s'enregistre, un clic
    arrête (demande du 02/12/2026). Un seul enregistrement à la fois, comme le ● de la liste des chaînes."""

    def __init__(self, app, petite, taille):
        super().__init__()
        self.app, self.petite = app, petite
        self.survole = False
        self.setFixedSize(taille, taille)
        self.setCursor(Qt.PointingHandCursor)
        # pulsation seulement pendant l'enregistrement lancé par ce bouton (demande corrigée du 02/12/2026 ;
        # d'abord, le ● battait tout le temps) : le ■ grossit et s'éclaire, entouré d'un halo rouge qui bat, une
        # fois toutes les 1,2 s ; au repos, ● rouge immobile
        self.battement = QTimer(self)
        self.battement.timeout.connect(self.update)
        self.rafraichir()

    def showEvent(self, e):
        self.rafraichir()

    def hideEvent(self, e):
        self.battement.stop()

    def enregistre(self):
        app, i = self.app, self.petite.index
        return app.enregistreur is not None and i is not None and bool(app.chaines) and app.chaine_enr is app.chaines[i]

    def rafraichir(self):
        en_cours = self.enregistre()
        self.setToolTip("Arrêter l'enregistrement" if en_cours else "Enregistrer cette chaîne")
        if en_cours and self.isVisible():
            if not self.battement.isActive():
                self.battement.start(40)
        else:
            self.battement.stop()
        self.update()

    def enterEvent(self, e):
        self.survole = True
        self.update()

    def leaveEvent(self, e):
        self.survole = False
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and self.petite.index is not None:
            QTimer.singleShot(0, garde(lambda: self.app.enregistrer_chaine(self.petite.index)))

    def mouseReleaseEvent(self, e):
        pass  # le clic s'arrête ici : la petite image ne passe pas en grand

    def mouseDoubleClickEvent(self, e):
        pass

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        p.setPen(Qt.NoPen)
        if self.survole:
            p.setBrush(PUCE)
            p.drawEllipse(r)
        c = r.center()
        if not self.enregistre():  # au repos : ● rouge immobile, un peu plus grand et plus clair au survol
            d = r.width() * (0.56 if self.survole else 0.48)
            p.setBrush(QColor("#ff5a4a") if self.survole else QColor(ROUGE))
            p.drawEllipse(QRectF(c.x() - d / 2, c.y() - d / 2, d, d))
            return
        # enregistrement en cours : k va de 0 à 1 puis revient à 0, toutes les 1,2 s
        k = 0.5 - 0.5 * math.cos(2 * math.pi * ((time.monotonic() % 1.2) / 1.2))
        rayon = r.width() / 2
        halo = QRadialGradient(c, rayon)
        lueur = QColor(255, 60, 45, round(30 + 190 * k))
        halo.setColorAt(0.0, lueur)
        halo.setColorAt(0.45, QColor(255, 60, 45, round(20 + 120 * k)))
        halo.setColorAt(1.0, QColor(255, 60, 45, 0))
        p.setBrush(halo)
        p.drawEllipse(c, rayon, rayon)
        # ■ : cette chaîne s'enregistre ; du rouge sombre au rouge vif
        sombre, vif = (150, 35, 28), (255, 80, 62)
        p.setBrush(QColor(*[round(a + (b - a) * k) for a, b in zip(sombre, vif)]))
        d = r.width() * (0.34 + 0.12 * k)
        p.drawRoundedRect(QRectF(c.x() - d / 2, c.y() - d / 2, d, d), d * 0.18, d * 0.18)


class Bulle(Carte):
    """Bulle du nom de la chaîne, du volume… en haut au centre de l'image, quelques secondes."""

    def __init__(self, app):
        super().__init__(app)
        s = app.echelle
        lay = QVBoxLayout(self)
        lay.setContentsMargins(round(14 * s), round(6 * s), round(14 * s), round(6 * s))
        self.texte = QLabel()
        self.texte.setStyleSheet(style_etiquette("white", 13, gras=True))
        lay.addWidget(self.texte)

    def ecrire(self, texte):
        self.texte.setText(texte)
        self.adjustSize()


class Message(Carte):
    """Message au milieu de l'image (Chargement…, chaîne indisponible)."""

    def __init__(self, app):
        super().__init__(app)
        s = app.echelle
        lay = QVBoxLayout(self)
        lay.setContentsMargins(round(18 * s), round(10 * s), round(18 * s), round(10 * s))
        self.texte = QLabel()
        self.texte.setAlignment(Qt.AlignCenter)
        self.texte.setWordWrap(True)
        self.texte.setStyleSheet(style_etiquette("#d0d6e2", 11))
        lay.addWidget(self.texte)

    def ecrire(self, texte, largeur_max):
        self.texte.setText(texte)
        self.texte.setMaximumWidth(largeur_max)
        self.adjustSize()


class Bande(Carte):
    """Bande d'enregistrement sous la télé : voyant rouge, chemin du MP4, durée (HH:MM:SS) et taille qui
    grossit (demande du 19/11/2026)."""

    def __init__(self, app):
        super().__init__(app)
        self.chemin = self.duree = self.taille = ""
        self.police = police(8)
        self.police_gras = police(8, gras=True)
        for nom in ("mousePressEvent", "mouseMoveEvent", "mouseReleaseEvent"):
            setattr(self, nom, getattr(self, "_" + nom))

    def _mousePressEvent(self, e):  # glisser la bande déplace la télé
        if e.button() == Qt.LeftButton:
            garde(self.app.appui_rail)()

    def _mouseMoveEvent(self, e):
        garde(self.app.glisse)()

    def _mouseReleaseEvent(self, e):
        garde(self.app.relache)()

    def ecrire(self, chemin, duree, taille):
        if (chemin, duree, taille) != (self.chemin, self.duree, self.taille):
            self.chemin, self.duree, self.taille = chemin, duree, taille
            self.update()

    def peindre(self, p):
        s = self.app.echelle
        l, h = self.width(), self.height()
        marge, d, ecart = 9 * s, 9 * s, 7 * s
        yc = h / 2
        # voyant : rond rouge lisse, reflet en haut à gauche
        g = QRadialGradient(marge + d * 0.35, yc - d * 0.15, d * 0.7)
        g.setColorAt(0, QColor("#ff9a8c"))
        g.setColorAt(0.55, QColor("#ef3b2c"))
        g.setColorAt(1, QColor("#9e1b12"))
        p.setPen(Qt.NoPen)
        p.setBrush(g)
        p.drawEllipse(QRectF(marge, yc - d / 2, d, d))
        mg = QFontMetrics(self.police_gras)
        x_taille = l - marge
        l_taille = mg.horizontalAdvance(self.taille)
        l_duree = mg.horizontalAdvance(self.duree)
        p.setFont(self.police_gras)
        p.setPen(QColor("#ff4a4a"))  # Mo en rouge vif, durée en vert menthe (demande du 19/11/2026)
        p.drawText(QRectF(x_taille - l_taille, 0, l_taille, h), Qt.AlignRight | Qt.AlignVCenter, self.taille)
        x_duree = x_taille - l_taille - ecart
        p.setPen(QColor("#7cf2c4"))
        p.drawText(QRectF(x_duree - l_duree, 0, l_duree, h), Qt.AlignRight | Qt.AlignVCenter, self.duree)
        x_chemin = marge + d + ecart
        place = x_duree - l_duree - ecart - x_chemin
        if place > 10:
            p.setFont(self.police)
            p.setPen(QColor("#c4cad6"))
            texte = QFontMetrics(self.police).elidedText(self.chemin, Qt.ElideMiddle, int(place))
            p.drawText(QRectF(x_chemin, 0, place, h), Qt.AlignLeft | Qt.AlignVCenter, texte)


# --- languette (barre de commandes) ----------------------------------------------
class BoutonRail(QWidget):
    """Bouton de la languette, style « Studio télé » : signe gris au repos ; allumé, il prend sa couleur avec
    une lueur (rouge, vert, doré) ou un trait bleu lumineux dessous (liste, aide ouvertes) ; au survol, pastille
    à peine éclairée et signe blanc (⏻ : pastille rouge)."""

    def __init__(self, parent, app, cle, texte, famille, taille, gras):
        super().__init__(parent)
        self.app, self.cle = app, cle
        self.texte, self.famille, self.taille, self.gras = texte, famille, taille, gras
        self.couleur = QColor(ICONE_ETEINTE)
        # emoji repeint dans cette couleur, relief gardé (📌 épinglée : punaise jaune, pas de pastille autour,
        # demande du 19/11/2026) ; un emoji garde sinon ses couleurs, quelle que soit la couleur du texte
        self.teinte = None
        self.signe_teint = None  # (clé, image) : l'emoji repeint, gardé tant que rien ne change
        self.lueur = None  # couleur de la lueur derrière le signe (alpha : sa force)
        self.barre = None  # couleur du trait lumineux sous le signe
        self.survole = False
        self.reduction = 1.0
        self.setCursor(Qt.PointingHandCursor)

    def regler(self, texte=None, couleur=None, lueur="garder", barre="garder", teinte="garder"):
        if texte is not None:
            self.texte = texte
        if couleur is not None:
            self.couleur = QColor(couleur)
        if teinte != "garder":
            self.teinte = None if teinte is None else QColor(teinte)
        if lueur != "garder":
            self.lueur = None if lueur is None else QColor(lueur)
        if barre != "garder":
            self.barre = None if barre is None else QColor(barre)
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        l, h, s = self.width(), self.height(), self.app.echelle
        k = self.reduction
        mx, my = max(2, round(l * 0.14)), max(1, round(h * 0.08))
        r = max(1.0, min(5 * s * k, (h - 2 * my) / 2, (l - 2 * mx) / 2))
        pastille = QRectF(mx, my, l - 2 * mx, h - 2 * my)
        if self.survole:
            p.setPen(Qt.NoPen)
            p.setBrush(SURVOL_ROUGE if self.cle == "eteindre" else QColor(255, 255, 255, 18))
            p.drawRoundedRect(pastille, r, r)
        if self.lueur is not None:
            force = self.lueur.alpha() if self.lueur.alpha() < 255 else 95
            lueur(p, QPointF(l / 2, h / 2), min(l, h) * 0.45, self.lueur, force)
        if self.barre is not None:  # trait lumineux sous le signe : halo puis trait
            trait = QRectF(l * 0.3, h - max(3.0, 5 * s * k), l * 0.4, max(1.5, 2.5 * s * k))
            halo(p, trait, self.barre, trait.height() / 2, round(3 * s), 110)
            p.setPen(Qt.NoPen)
            p.setBrush(self.barre)
            p.drawRoundedRect(trait, trait.height() / 2, trait.height() / 2)
        p.setFont(police(max(6.0, self.taille * k), self.gras, self.famille))
        if self.teinte is not None:
            p.drawImage(0, 0, self.image_teinte(p.font()))
            return
        blanc = self.survole and self.lueur is None and self.cle != "pip"  # PIP reste vert au survol
        p.setPen(QColor("white") if blanc else self.couleur)
        p.drawText(self.rect(), Qt.AlignCenter, self.texte)

    def image_teinte(self, fonte):
        """L'emoji dessiné à part puis repeint dans self.teinte : chaque point garde sa transparence et sa
        clarté (relief de la punaise), seule la couleur change."""
        cle = (self.texte, fonte.key(), self.width(), self.height(), self.teinte.rgba())
        if self.signe_teint is not None and self.signe_teint[0] == cle:
            return self.signe_teint[1]
        image = QImage(self.width(), self.height(), QImage.Format_ARGB32)
        image.fill(Qt.transparent)
        q = QPainter(image)
        q.setRenderHint(QPainter.Antialiasing)
        q.setFont(fonte)
        q.drawText(image.rect(), Qt.AlignCenter, self.texte)
        q.end()
        points = [(x, y, image.pixelColor(x, y)) for y in range(image.height()) for x in range(image.width())]
        clartes = [0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue() for _, _, c in points if c.alpha()]
        plus_clair = max(clartes, default=1.0) or 1.0
        t = self.teinte
        for x, y, c in points:
            if c.alpha():
                k = 0.55 + 0.6 * (0.299 * c.red() + 0.587 * c.green() + 0.114 * c.blue()) / plus_clair
                image.setPixelColor(x, y, QColor(min(255, round(t.red() * k)), min(255, round(t.green() * k)),
                                                 min(255, round(t.blue() * k)), c.alpha()))
        self.signe_teint = (cle, image)
        return image

    def enterEvent(self, e):
        self.survole = True
        self.update()
        garde(self.app.survol_rail)(self.cle)

    def leaveEvent(self, e):
        self.survole = False
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            coin = self.app.zone_rail()  # haut ou bas de la languette : coin gauche de la télé, on l'agrandit
            if coin:
                garde(self.app.appui_rail)(coin)
            else:
                garde(self.app.clic_rail)(self.cle)

    def mouseMoveEvent(self, e):
        if self.app.action:
            garde(self.app.glisse)()

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton and self.app.action:
            garde(self.app.relache)()

    def wheelEvent(self, e):
        garde(self.app.molette)(e.angleDelta().y())


class Languette(Carte):
    """Languette fixe collée au bord gauche de la télé, hors de l'image ; le fond sert de poignée."""

    def __init__(self, app):
        super().__init__(app, arrondi=False)
        self.cotes_bleus = ("haut", "bas", "gauche")
        self.traits = []  # ordonnées des liserés entre deux boutons

    def peindre(self, p):
        p.setRenderHint(QPainter.Antialiasing, False)
        p.setPen(QPen(QColor("#161a22"), 1))  # séparations à peine visibles sur le noir
        l = self.width()
        for y in self.traits:
            p.drawLine(round(l * 0.2), y, round(l * 0.8), y)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            garde(self.app.appui_rail)(self.app.zone_rail())

    def mouseMoveEvent(self, e):
        garde(self.app.glisse)()

    def mouseReleaseEvent(self, e):
        garde(self.app.relache)()

    def wheelEvent(self, e):
        garde(self.app.molette)(e.angleDelta().y())


# --- télé et petites images ----------------------------------------------------------
class ZoneVideo(QWidget):
    """Fenêtre où VLC dessine l'image ; les clics y arrivent (VLC ne les prend pas)."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.setAttribute(Qt.WA_NativeWindow)
        self.setAutoFillBackground(True)
        pal = self.palette()
        pal.setColor(QPalette.Window, QColor("black"))
        self.setPalette(pal)

    def mousePressEvent(self, e):
        app = self.app
        if e.button() == Qt.LeftButton:
            garde(app.appui)()
        elif e.button() == Qt.RightButton:
            garde(app.menu_contextuel)()
        elif e.button() == Qt.MiddleButton:
            garde(app.couper_son)()

    def mouseMoveEvent(self, e):
        if e.buttons() & Qt.LeftButton:
            garde(self.app.glisse)()

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            garde(self.app.relache)()

    def mouseDoubleClickEvent(self, e):
        if e.button() == Qt.LeftButton:
            garde(self.app.basculer_plein_ecran)()

    def wheelEvent(self, e):
        garde(self.app.molette)(e.angleDelta().y())


class Tele(QWidget):
    """Fenêtre principale : l'image, entourée d'un liseré bleu de 1 px (sauf côté languette)."""

    def __init__(self, app):
        super().__init__(None, Qt.Window | Qt.FramelessWindowHint)
        self.app = app
        self.setAutoFillBackground(True)
        pal = self.palette()
        pal.setColor(QPalette.Window, QColor(BLEU))
        self.setPalette(pal)
        self.setFocusPolicy(Qt.StrongFocus)
        self.marges = (0, 1, 1, 1)  # gauche (côté languette), haut, droite, bas
        self.video = ZoneVideo(self, app)

    def resizeEvent(self, e):
        self.placer_video()

    def placer_video(self):
        g, h, d, b = self.marges
        self.video.setGeometry(g, h, max(1, self.width() - g - d), max(1, self.height() - h - b))

    def keyPressEvent(self, e):
        garde(self.app.touche)(e)

    def closeEvent(self, e):
        e.ignore()
        QTimer.singleShot(0, garde(self.app.quitter))


class FenetrePip(QWidget):
    """Petite image : bandeau « PIP n · chaîne » en haut, ● pour l'enregistrer, ✕ au survol, puis l'image
    (sans son)."""

    def __init__(self, app, petite):
        super().__init__(app.tele, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus)
        self.app, self.petite = app, petite
        s = app.echelle
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAutoFillBackground(True)
        pal = self.palette()
        pal.setColor(QPalette.Window, NOIR)
        self.setPalette(pal)
        self.hauteur_bandeau = app.hauteur_titre_pip
        self.croix = BoutonCroix(app, lambda: app.fermer_pip(petite), self.hauteur_bandeau - round(4 * s))
        self.croix.setParent(self)
        self.croix.hide()
        self.enr = BoutonEnrPip(app, petite, self.hauteur_bandeau)  # ● : enregistrer sa chaîne, toute la hauteur
        self.enr.setParent(self)
        self.video = QWidget(self)
        self.video.setAttribute(Qt.WA_NativeWindow)
        self.video.setAutoFillBackground(True)
        pal = self.video.palette()
        pal.setColor(QPalette.Window, QColor("black"))
        self.video.setPalette(pal)
        self.winId()
        arrondir(self, COINS_PETITS, bordure=VERT)  # cerclée de vert par Windows 11 (style « Studio télé »)

    def resizeEvent(self, e):
        s, hb = self.app.echelle, self.hauteur_bandeau
        self.video.setGeometry(0, hb, self.width(), max(1, self.height() - hb))
        t = self.croix.width()
        self.croix.move(self.width() - t - round(3 * s), (hb - t) // 2)
        self.enr.move(self.width() - t - round(4 * s) - self.enr.width(), 0)  # juste à gauche du ✕

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        s, hb, app = self.app.echelle, self.hauteur_bandeau, self.app
        p.fillRect(QRect(0, 0, self.width(), hb), QColor("#07090d"))
        badge = QRectF(4 * s, 3 * s, 40 * s, hb - 6 * s)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(VERT))
        p.drawRoundedRect(badge, 4 * s, 4 * s)
        p.setFont(police(7.5, gras=True))
        p.setPen(QColor("#06210f"))
        p.drawText(badge, Qt.AlignCenter, f"PIP {self.petite.numero}")
        if self.petite.index is not None and app.chaines:
            c = app.chaines[self.petite.index]
            texte = f"{c['numero']}  {c['nom']}" + ("  ·  indisponible" if self.petite.indisponible else "")
            zone = QRectF(badge.right() + 7 * s, 0,
                          self.width() - badge.right() - 15 * s - self.croix.width() - self.enr.width(), hb)
            f = police(8)
            p.setFont(f)
            p.setPen(QColor("#ff8a7a") if self.petite.indisponible else QColor("#cfd5e2"))
            p.drawText(zone, Qt.AlignLeft | Qt.AlignVCenter,
                       QFontMetrics(f).elidedText(texte, Qt.ElideRight, int(zone.width())))

    # clics sur le bandeau ou l'image (l'image de VLC laisse passer la souris)
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            garde(self.app.appui_pip)(self.petite)
        elif e.button() == Qt.RightButton:
            garde(self.app.menu_pip)(self.petite)

    def mouseMoveEvent(self, e):
        if e.buttons() & Qt.LeftButton:
            garde(self.app.glisse)()

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            garde(self.app.relache_pip)(self.petite)

    def mouseDoubleClickEvent(self, e):
        if e.button() == Qt.LeftButton:
            garde(self.app.double_clic_pip)(self.petite)

    def wheelEvent(self, e):
        garde(self.app.molette)(e.angleDelta().y())


# --- Application ---------------------------------------------------------------
class RVTV:
    def __init__(self):
        self.qapp = QApplication.instance()
        self.echelle = QGuiApplication.primaryScreen().logicalDotsPerInch() / 96
        self.reglages = self.lire_reglages()
        self.chaines = []
        self.index = 0
        self.epingle = False
        self.plein = False
        self.avant_plein = None
        self.muet = False
        self.volume_applique = False
        self.version_posee = False  # « v1.0 » écrit dans l'image une fois la vidéo reçue
        self.version_montree = None  # « v1.0 » visible (True) ou caché sous PIP 1 (False)
        self.action = None
        self.depart = None
        self.curseur = None
        self.curseur_rail = None  # flèches posées sur le haut ou le bas de la languette
        self.saisie = ""
        self.minuteurs = {}
        self.fonctions_minuteurs = {}
        self.cumul_molette = 0
        self.liste_ouverte = False
        self.cote_liste = "gauche"
        self.visibles = []
        self.filtre_liste = ""  # recherche tapée dans la liste des chaînes
        self.enregistreur = None
        self.debut_enr = 0.0
        self.fichier_enr = ""
        self.flux_restants = []
        self.flux_enr_restants = []
        self.chaine_enr = None
        self.qualite_enr = ""
        self.debut_flux_enr = 0.0
        self.qualite_en_cours = ""
        self.adresse_en_cours = ""
        self.debut_flux = 0.0
        self.reduite = False  # télé cachée, icône près de l'horloge
        self.cadre_reduit = None
        self.pips = []
        self.pip_derniere = None  # dernière petite image touchée : celle que la flèche en cercle échange
        self.depart_pip = (0, 0)
        self.pip_glissee = None  # petite image Aéro qu'on fait glisser le long des bords
        self.decalage_pip = (0, 0)  # point saisi dans cette petite image
        self.double_pip = False  # second relâchement d'un double-clic sur une petite image
        self.volet_tenu = False  # ouvert par le clic droit, loin de la souris : il attend qu'elle y vienne
        self.ligne_survolee = None
        self.cascade_n = None
        self.panneau = self.volet_pip = self.cascade_pip = self.fenetre_aide = None

        s = self.echelle
        self.bord = max(6, int(8 * s))
        self.ecart = round(6 * s)  # espace entre la télé (ou sa languette) et une carte posée à côté
        self.largeur_rail = int(34 * s)
        self.largeur_pleine = int(280 * s)
        self.hauteur_bande = round(24 * s)
        self.hauteur_titre_pip = max(16, round(19 * s))  # bandeau « PIP 1 » en haut d'une petite image

        self.tele = Tele(self)
        self.tele.setWindowTitle("PipTele-multiscreen")
        self.tele.setWindowIcon(QIcon(os.path.join(ICI, "RV.TV.ico")))
        self.video = self.tele.video
        x, y, l, h = self.position_de_depart()
        self.tele.setGeometry(x, y, l, h)
        self.tele.show()
        self.hwnd = int(self.tele.winId())

        self.creer_rail()
        self.bulle = Bulle(self)
        self.message = Message(self)
        self.bande = Bande(self)
        try:
            self.icone_notif = IconeNotification(os.path.join(ICI, "RV.TV.ico"))
        except Exception:
            noter_erreur()
            self.icone_notif = None  # réduction ordinaire, dans la barre des tâches

        self.vlc = None  # VLC est chargé dans demarrer(), une fois la fenêtre affichée
        self.lecteur = None
        QTimer.singleShot(60, garde(self.demarrer))
        self.minuteur_surveillance = QTimer()
        self.minuteur_surveillance.timeout.connect(self.surveiller)
        self.minuteur_surveillance.start(150)

    # --- réglages et minuteurs ------------------------------------------------
    def lire_reglages(self):
        reglages = dict(REGLAGES_DEFAUT)
        try:
            with open(FICHIER_REGLAGES, encoding="utf-8") as f:
                reglages.update(json.load(f))
        except Exception:
            pass
        return reglages

    def sauver(self):
        if self.plein and self.avant_plein:
            x, y, l, _ = self.avant_plein
        elif self.reduite and self.cadre_reduit:
            x, y, l, _ = self.cadre_reduit
        else:
            x, y, l, _ = self.cadre()
        self.reglages.update({"x": x, "y": y, "largeur": l, "epingle": self.epingle})
        try:
            with open(FICHIER_REGLAGES, "w", encoding="utf-8") as f:
                json.dump(self.reglages, f, ensure_ascii=False, indent=1)
        except Exception:
            pass

    def sauver_plus_tard(self):
        self.plus_tard("sauver", 1000, self.sauver)

    def plus_tard(self, nom, delai, fonction):
        t = self.minuteurs.get(nom)
        if t is None:
            t = self.minuteurs[nom] = QTimer()
            t.setSingleShot(True)
            t.timeout.connect(garde(lambda n=nom: self.fonctions_minuteurs[n]()))
        self.fonctions_minuteurs[nom] = fonction
        t.start(delai)

    def annuler_minuteur(self, nom):
        if nom in self.minuteurs:
            self.minuteurs[nom].stop()

    def position_de_depart(self):
        l = max(int(LARGEUR_MINI * self.echelle), int(self.reglages.get("largeur") or 640))
        h = round(l / RAPPORT)
        x, y = self.reglages.get("x"), self.reglages.get("y")
        if x is None or y is None or not point_sur_un_ecran(x + l // 2, y + h // 2):
            _, zone = ecran_de(point=(0, 0))
            marge = int(24 * self.echelle)
            x, y = zone.right - l - marge, zone.bottom - h - marge
        return int(x), int(y), l, h

    # --- languette ------------------------------------------------------------
    def creer_rail(self):
        self.rail = Languette(self)
        self.boutons = {}
        self.fonctions_rail = {}
        emoji, icones = "Segoe UI Emoji", "Segoe MDL2 Assets"
        for cle, signe, fonction, famille, taille, gras in (
                ("liste", "☰", self.basculer_liste, emoji, 12, False),
                ("epingle", "📌", self.basculer_epingle, emoji, 12, False),
                ("reduire", ICONE_REDUIRE, self.reduire, icones, 12, False),
                ("enregistrer", "●", self.basculer_enregistrement, emoji, 12, False),
                ("son", ICONE_SON, self.couper_son, icones, 12, False),
                ("pip", "PIP", self.basculer_pip, "Segoe UI", 8, True),
                ("echanger", ICONE_ECHANGER, self.echanger_pip, icones, 12, False),
                ("aide", "?", self.basculer_aide, "Segoe UI", 12, True),
                ("eteindre", ICONE_ETEINDRE, self.quitter, icones, 12, False)):
            self.boutons[cle] = BoutonRail(self.rail, self, cle, signe, famille, taille, gras)
            self.fonctions_rail[cle] = fonction
        self.duree_enr = QLabel(self.rail)
        self.duree_enr.setAlignment(Qt.AlignCenter)
        self.duree_enr.setStyleSheet(style_etiquette(ROUGE, 8, gras=True))
        self.duree_enr.hide()
        # de haut en bas ; « trait » : liseré entre deux boutons ; ⏻ seul, collé en bas, « ? » juste au-dessus
        self.haut_rail = ["liste", "trait", "epingle", "trait", "reduire", "trait", "enregistrer", "duree",
                          "trait", "son", "trait", "pip", "trait", "echanger"]
        self.bas_rail = ["trait", "aide", "trait", "eteindre"]
        self.hauteur_rail = None
        self.peindre_boutons()

    def survol_rail(self, cle):
        if cle == "pip":  # le survol de PIP déploie son menu à droite (demande du 19/11/2026)
            self.montrer_volet_pip()

    def grandissement(self, h):
        """Télé plus haute que HAUTEUR_REPERE : languette et boutons agrandis dans la même proportion."""
        return max(1.0, h / (HAUTEUR_REPERE * self.echelle))

    def largeur_rail_pour(self, h):
        return int(34 * self.echelle * self.grandissement(h))

    def disposer_rail(self, h):
        """Range tous les boutons sur la hauteur de la télé, ni plus ni moins (demande du 17/11/2026) :
        si la télé est trop basse pour leur taille normale, ils rapetissent ensemble ; plus haute que
        HAUTEUR_REPERE, ils grandissent avec elle (demande du 21/11/2026)."""
        enregistre = self.enregistreur is not None
        if (h, enregistre) == self.hauteur_rail:
            return
        self.hauteur_rail = (h, enregistre)
        normales = {"duree": 15, "trait": 1}  # hauteurs normales en pixels ; un bouton : 32

        def hauteur(cle):
            return normales.get(cle, 32) * self.echelle

        s = min(self.grandissement(h), h / sum(hauteur(c) for c in self.haut_rail + self.bas_rail))
        r = self.largeur_rail
        traits = []

        def poser(cle, y):
            haut = hauteur(cle) * s
            if cle == "trait":
                traits.append(round(y))
                return max(1.0, haut)
            # hors enregistrement, ● prend aussi la place du compteur ; pendant, ■ en haut, compteur dessous
            if cle == "enregistrer" and not enregistre:
                haut += hauteur("duree") * s
            if cle == "duree":
                if not enregistre:
                    self.duree_enr.hide()
                    return 0.0
                self.duree_enr.setStyleSheet(style_etiquette(ROUGE, max(6, round(8 * s)), gras=True))
                self.duree_enr.setGeometry(0, round(y), r, max(1, round(haut)))
                self.duree_enr.show()
            else:
                b = self.boutons[cle]
                b.reduction = s
                b.setGeometry(0, round(y), r, max(1, round(y + haut) - round(y)))
            return haut

        y = 0.0
        for cle in self.haut_rail:
            y += poser(cle, y)
        y = h - sum(max(1.0, hauteur(c) * s) if c == "trait" else hauteur(c) * s for c in self.bas_rail)
        for cle in self.bas_rail:
            y += poser(cle, y)
        self.rail.traits = traits
        self.rail.update()

    def clic_rail(self, cle):
        fonction = self.fonctions_rail[cle]
        if self.menu_pip_ouvert() and cle != "pip":  # un autre bouton replie le menu PIP
            self.fermer_volet_pip()
        fonction()
        if cle != "liste" and not self.liste_ouverte:  # liste ouverte : elle garde le clavier
            self.reprendre_la_main()

    def peindre_boutons(self):
        """Style « Studio télé » : boutons gris au repos ; un bouton actif s'allume dans sa couleur."""
        b = self.boutons
        for bouton in b.values():
            bouton.regler(couleur=ICONE_ETEINTE, lueur=None, barre=None, teinte=None)
        if self.epingle:  # épinglée : la punaise elle-même en jaune, sans pastille ni lueur (demande du 19/11/2026)
            b["epingle"].regler(teinte=DORE)
        if self.liste_ouverte:  # liste ouverte : signe blanc, trait bleu lumineux dessous
            b["liste"].regler(couleur="white", barre=BLEU_VIF)
        b["pip"].regler(couleur=VERT)  # PIP écrit en vert, sans contour ni lueur (demande du 19/11/2026)
        if self.aide_ouverte():
            b["aide"].regler(couleur="white", barre=BLEU_VIF)
        if not self.pips:  # flèche d'échange éteinte tant qu'il n'y a pas de petite image
            b["echanger"].regler(couleur="#3d434d")
        if self.muet:  # son coupé : haut-parleur barré, doré allumé
            b["son"].regler(texte=ICONE_MUET, couleur=DORE, lueur=DORE)
        else:
            b["son"].regler(texte=ICONE_SON)
        if self.enregistreur is not None:
            halo_rouge, signe = self.couleurs_pulsation()
            b["enregistrer"].regler(texte="■", couleur=signe, lueur=halo_rouge)
        else:  # ● toujours rouge, prêt à enregistrer
            b["enregistrer"].regler(texte="●", couleur=ROUGE_VIF)

    def couleurs_pulsation(self):
        """Pendant l'enregistrement, ■ et sa lueur pulsent doucement (un battement toutes les 1,6 s)."""
        phase = ((time.monotonic() - self.debut_enr) % 1.6) / 1.6
        k = (0.5 - 0.5 * math.cos(2 * math.pi * phase))
        lueur_rouge = QColor(ROUGE_VIF)
        lueur_rouge.setAlpha(round(50 + 110 * k))
        return lueur_rouge, melange("#c0281e", "#ff5a4a", k)

    def pulser(self):
        if self.enregistreur is None:
            return
        halo_rouge, signe = self.couleurs_pulsation()
        self.boutons["enregistrer"].regler(texte="■", couleur=signe, lueur=halo_rouge)
        self.plus_tard("pulsation", 60, self.pulser)

    # --- bulle, message, bande -----------------------------------------------------
    def afficher(self, texte, duree=2500):
        if self.reduite:  # télé cachée : la bulle ne s'affiche pas seule sur le bureau
            return
        self.bulle.ecrire(texte)
        self.placer_annexes()
        self.bulle.show()
        self.bulle.raise_()
        self.plus_tard("bulle", duree, self.bulle.hide)

    def montrer_message(self, texte):
        if texte:
            _, _, l, _ = self.cadre()
            self.message.ecrire(texte, round(l * 0.8))
            self.placer_annexes()
            if not self.reduite:
                self.message.show()
        else:
            self.message.hide()

    def maj_bande(self):
        try:
            octets = os.path.getsize(self.fichier_enr)
        except OSError:
            octets = 0
        s = int(time.monotonic() - self.debut_enr)
        self.bande.ecrire(self.fichier_enr, f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}",
                          taille_lisible(octets))

    # --- placement ---------------------------------------------------------------------
    def cadre(self):
        g = self.tele.geometry()
        return g.x(), g.y(), g.width(), g.height()

    def poser(self, x, y, l, h):
        self.tele.setGeometry(int(x), int(y), int(l), int(h))

    def placer_annexes(self):
        x, y, l, h = self.cadre()
        self.largeur_rail = self.largeur_rail_pour(h)  # la languette s'élargit avec la télé
        r, s, e = self.largeur_rail, self.echelle, self.ecart
        m = int(8 * s)
        # toujours de la hauteur de la télé : ce sont les boutons qui s'y ajustent ; cachée en plein écran, où
        # barre et menus disparaissent (demande du 02/12/2026 ; jusque-là elle y restait visible)
        self.rail.setGeometry(x - r, y, r, h)
        self.disposer_rail(h)
        if self.plein:
            self.rail.hide()
        elif not self.reduite and not self.rail.isVisible():
            self.rail.show()
        if self.bulle.isVisible() or True:
            # en haut au centre de l'image (en haut à gauche jusqu'au 02/12/2026, déplacée pour un PIP 4 essayé
            # puis abandonné ; laissée au centre)
            self.bulle.move(x + (l - self.bulle.width()) // 2, y + m)
        if self.message.isVisible() or self.message.texte.text():
            self.message.move(x + (l - self.message.width()) // 2, y + (h - self.message.height()) // 2)
        if self.panneau is not None and self.liste_ouverte:
            w = self.largeur_pleine
            if self.plein:  # plein écran : pas de place à côté, la liste se pose sur l'image, à gauche
                self.panneau.setGeometry(x + e, y + e, w, h - 2 * e)
            else:
                # à gauche de la languette s'il y a la place sur l'écran ; sinon à droite de la télé
                _, zone = ecran_de(hwnd=self.hwnd)
                place_gauche, place_droite = x - r - e - zone.left, zone.right - (x + l + e)
                gauche = place_gauche >= w or place_gauche >= place_droite
                self.cote_liste = "gauche" if gauche else "droite"
                px = x - r - e - w if gauche else x + l + e
                self.panneau.setGeometry(px, y, w, h)
        if self.pips:
            # petites images : 30 % de la largeur ; incrustées, chacune dans son coin, loin des bords qui servent
            # à changer la taille ; en Aéro, hors de l'image à leur place le long des bords ; sans place sur
            # l'écran de leur côté, à un autre bord qui en a (demande du 02/12/2026 : télé poussée en haut ou
            # en bas de l'écran, une partie passait dans l'image, l'autre restait dehors) ; incrustées seulement
            # en plein écran ou sans place à aucun bord
            lp = round(l * 0.30)
            hp = round(lp / RAPPORT) + self.hauteur_titre_pip
            marge = max(2 * self.bord, round(l * 0.02))
            aero = self.disposition_pip() == "aero" and not self.plein
            # liste des chaînes ouverte à droite de la télé : elle couvrirait les petites images du bord droit ;
            # elles passent au bord haut ou bas, du côté où l'écran a le plus de place, et reviennent à droite
            # quand la liste se ferme (demande du 02/12/2026)
            liste_a_droite = self.liste_ouverte and self.cote_liste == "droite"
            bords, parts = {}, {}
            for p in self.pips:
                bords[p], parts[p] = p.bord, p.part
                if aero and liste_a_droite and p.bord == "droite":
                    bords[p], parts[p] = self.bord_libre(lp, hp), 1.0
                elif aero and self.position_aero(p.bord, p.part, lp, hp) is None:
                    bords[p], parts[p] = self.autre_bord(p.bord, p.part, lp, hp, sans_droite=liste_a_droite)
            places = {p: self.position_aero(bords[p], parts[p], lp, hp) if aero and bords[p] else None
                      for p in self.pips}
            tailles = self.empiler_aero(places, bords, parts, lp, hp)
            for p in self.pips:
                place = places[p]
                p.incrustee = place is None
                lq, hq = tailles.get(p, (lp, hp))
                if place is None:
                    qx = x + marge if "gauche" in p.coin else x + l - lp - marge
                    qy = y + marge if "haut" in p.coin else y + h - hp - marge
                else:
                    qx, qy = place
                p.fenetre.setGeometry(qx, qy, lq, hq)
                # plein écran : rien d'autre que ✕ et l'échange (demande du 02/12/2026), donc pas de ●
                p.fenetre.enr.setVisible(not self.plein)
        if self.enregistreur is not None:
            # bande de l'enregistrement : sous la télé et sa languette ; à défaut de place en bas de l'écran
            # (ou en plein écran), sur le bas de l'image
            hb = self.hauteur_bande
            _, zone = ecran_de(hwnd=self.hwnd)
            if not self.plein and y + h + e + hb <= zone.bottom:
                self.bande.setGeometry(x - r, y + h + e, l + r, hb)
            else:
                self.bande.setGeometry(x + e, y + h - hb - e, l - 2 * e, hb)
        if self.aide_ouverte():
            self.placer_aide()

    def reprendre_la_main(self):
        self.tele.activateWindow()
        self.tele.setFocus()

    # --- épingler, plein écran, réduire, fermer ------------------------------
    def annexes(self):
        return [w for w in (self.rail, self.bulle, self.message, self.panneau, *[p.fenetre for p in self.pips],
                            self.volet_pip, self.cascade_pip, self.fenetre_aide, self.bande) if w is not None]

    def appliquer_dessus(self):
        dessus = self.epingle or self.plein
        for w in [self.tele] + self.annexes():
            au_dessus(w, dessus)

    def basculer_epingle(self, afficher=True):
        self.epingle = not self.epingle
        self.appliquer_dessus()
        self.peindre_boutons()
        if afficher:
            self.afficher("📌 Épinglée : reste ici, par-dessus" if self.epingle else "Libre : se déplace")
        self.sauver()

    def basculer_plein_ecran(self):
        """Plein écran (demande du 02/12/2026) : l'image prend tout l'écran ; languette, liste, menu PIP et
        aide disparaissent ; les petites images déjà ouvertes restent incrustées (✕ pour en fermer une, clic pour
        l'échanger), aucune ne s'ouvre ; le clic droit garde son menu. Double-clic : tout revient."""
        if not self.plein:
            self.avant_plein = self.cadre()
            pos = QCursor.pos()  # l'écran où l'on a double-cliqué
            ecran, _ = ecran_de(point=(pos.x(), pos.y()))
            self.plein = True
            self.cacher_liste()
            self.fermer_volet_pip()
            if self.aide_ouverte():
                self.basculer_aide()
            self.poser(ecran.left, ecran.top, ecran.right - ecran.left, ecran.bottom - ecran.top)
        else:
            self.plein = False
            self.poser(*self.avant_plein)
        self.appliquer_dessus()
        self.placer_annexes()
        self.peindre_boutons()

    def reduire(self):
        """La télé quitte l'écran et la barre des tâches ; son icône va près de l'horloge (demande du
        17/11/2026, comme Spotify). Le son et l'enregistrement continuent."""
        self.cacher_liste()
        if self.icone_notif is None:  # icône impossible : réduction ordinaire
            user32.ShowWindow(self.hwnd, SW_MINIMIZE)
            return
        if not user32.IsIconic(self.hwnd):
            self.cadre_reduit = self.cadre()
        self.reduite = True
        self.icone_notif.montrer(self.texte_icone())
        self.fermer_volet_pip()
        for w in self.annexes():
            w.hide()
        self.tele.hide()
        # Windows note la nouvelle icône un instant après son arrivée : on la sort alors de « ^ »
        QTimer.singleShot(1500, garde(sortir_icone_du_chevron))

    def revenir(self):
        """Clic sur l'icône près de l'horloge : la télé revient à sa place, l'icône s'en va."""
        self.reduite = False
        self.tele.show()
        if self.cadre_reduit:
            self.poser(*self.cadre_reduit)
        if not self.plein:  # en plein écran, la languette reste cachée
            self.rail.show()
        for p in self.pips:
            p.fenetre.show()
        if self.enregistreur is not None:
            self.bande.show()
        self.appliquer_dessus()
        self.placer_annexes()
        self.icone_notif.cacher()
        self.reprendre_la_main()

    def texte_icone(self):
        if not self.chaines:
            return "PipTele-multiscreen"
        c = self.chaines[self.index]
        return f"PipTele-multiscreen : {c['numero']} {c['nom']}" + (" (enregistrement)" if self.enregistreur else "")

    def quitter(self, *_):
        self.minuteur_surveillance.stop()
        if self.icone_notif is not None:
            self.icone_notif.detruire()
            self.icone_notif = None
        self.sauver()
        for w in self.annexes():
            w.hide()
        self.tele.hide()
        self.arreter_enregistrement(afficher=False)
        for lecteur in [p.lecteur for p in self.pips] + [self.lecteur]:
            try:
                lecteur.stop()
            except Exception:
                pass
        self.qapp.quit()

    # --- souris ---------------------------------------------------------------
    def zone(self, x, y):
        """Bord ou coin sous la souris (n, s, e, w, ne…), pour changer la taille ; x, y dans la télé."""
        _, _, l, h = self.cadre()
        b = self.bord
        z = ""
        if y < b:
            z += "n"
        elif y >= h - b:
            z += "s"
        if x < b:
            z += "w"
        elif x >= l - b:
            z += "e"
        return z

    def appui(self):
        self.reprendre_la_main()
        if self.menu_pip_ouvert():  # un clic sur l'image replie le menu PIP
            self.fermer_volet_pip()
        if self.epingle or self.plein:
            self.action = None
            return
        pos = QCursor.pos()
        x, y, _, _ = self.cadre()
        self.action = self.zone(pos.x() - x, pos.y() - y) or "deplacer"
        self.depart = (pos.x(), pos.y()) + self.cadre()

    def zone_rail(self):
        """Haut et bas de la languette : coins gauches de la télé (nw, sw), pour l'agrandir comme par ses coins
        droits (demande du 21/11/2026) ; '' ailleurs sur la languette."""
        if self.epingle or self.plein or not self.rail.isVisible():
            return ""
        pos = QCursor.pos()
        g = self.rail.geometry()
        x, y = pos.x() - g.x(), pos.y() - g.y()
        if not (0 <= x < g.width() and 0 <= y < g.height()):
            return ""
        if y < self.bord:
            return "nw"
        if y >= g.height() - self.bord:
            return "sw"
        return ""

    def appui_rail(self, coin=""):
        self.reprendre_la_main()
        if self.epingle or self.plein:
            self.action = None
            return
        pos = QCursor.pos()
        self.action = coin or "deplacer"
        self.depart = (pos.x(), pos.y()) + self.cadre()

    def glisse(self):
        if not self.action:
            return
        if self.action == "pip":  # petite image Aéro : elle glisse le long des bords
            self.glisser_pip_aero()
            return
        pos = QCursor.pos()
        px, py, x0, y0, l0, h0 = self.depart
        dx, dy = pos.x() - px, pos.y() - py
        if self.action == "deplacer":
            self.poser(x0 + dx, y0 + dy, l0, h0)
        else:
            a = self.action
            l = l0 + dx if "e" in a else l0 - dx if "w" in a else None
            h = h0 + dy if "s" in a else h0 - dy if "n" in a else None
            if l is None:
                l = h * RAPPORT
            elif h is not None and abs(dy) * RAPPORT > abs(dx):
                l = h * RAPPORT
            l = max(int(LARGEUR_MINI * self.echelle), int(round(l)))
            h = round(l / RAPPORT)
            x = x0 + l0 - l if "w" in a else x0
            y = y0 + h0 - h if "n" in a else y0
            self.poser(x, y, l, h)
        self.placer_annexes()

    def relache(self):
        if self.action:
            self.action = None
            self.pip_glissee = None
            self.placer_annexes()
            self.sauver()

    def molette(self, delta):
        # un cran de molette = 120 ; un pavé tactile envoie de petits pas, cumulés ici
        self.cumul_molette += delta
        crans = int(self.cumul_molette / 120)
        if crans:
            self.cumul_molette -= crans * 120
            self.changer_volume(5 * crans)

    def surveiller(self):
        try:
            self.surveiller_une_fois()
        except Exception:
            noter_erreur()

    def surveiller_une_fois(self):
        if self.icone_notif is not None:
            if self.reduite and self.icone_notif.clique:  # clic sur l'icône près de l'horloge
                self.revenir()
            elif not self.reduite and user32.IsIconic(self.hwnd):  # réduite par la barre des tâches
                self.reduire()
        # forme du pointeur sur les bords (flèches de redimensionnement) ; rien d'autre n'apparaît
        pos = QCursor.pos()
        px, py = pos.x(), pos.y()
        fenetre = user32.WindowFromPoint(wintypes.POINT(px, py))
        sur_tele = fenetre and user32.GetAncestor(fenetre, GA_ROOT) == self.hwnd
        curseur = None
        if sur_tele and self.action is None and not (self.epingle or self.plein):
            x, y, _, _ = self.cadre()
            curseur = CURSEURS.get(self.zone(px - x, py - y))
        if curseur != self.curseur and self.action is None:
            self.curseur = curseur
            if curseur is None:
                self.video.unsetCursor()
            else:
                self.video.setCursor(curseur)
        # haut et bas de la languette (coins gauches) : flèches de redimensionnement par-dessus les boutons
        if self.action is None:
            sur_rail = fenetre and user32.GetAncestor(fenetre, GA_ROOT) == int(self.rail.winId())
            curseur_rail = CURSEURS.get(self.zone_rail()) if sur_rail else None
            if curseur_rail != self.curseur_rail:
                if self.curseur_rail is not None:
                    QApplication.restoreOverrideCursor()
                if curseur_rail is not None:
                    QApplication.setOverrideCursor(curseur_rail)
                self.curseur_rail = curseur_rail
        self.suivre_croix_pip(px, py)
        self.suivre_volet_pip(px, py)
        if self.lecteur is None:  # VLC pas encore chargé
            return
        if not self.volume_applique and self.lecteur.is_playing():
            self.volume_applique = self.lecteur.audio_set_volume(self.reglages["volume"]) == 0
            self.lecteur.audio_set_mute(self.muet)
        if self.lecteur.has_vout():
            if not self.version_posee:
                self.version_posee = self.poser_version()
            # caché tant qu'une petite image incrustée occupe le coin bas droit : elle le coupait en deux
            montree = not any(p.incrustee and p.coin == COINS_PIP[0] for p in self.pips)
            if self.version_posee and montree != self.version_montree:
                self.lecteur.video_set_marquee_int(vlc.VideoMarqueeOption.Enable, int(montree))
                self.version_montree = montree
        if self.lecteur.get_state() in (vlc.State.Error, vlc.State.Ended) and self.chaines:
            if self.flux_restants and time.monotonic() - self.debut_flux < ESSAI_FLUX:
                self.lancer_flux()  # flux refusé par la Freebox : on essaie le suivant (HD → auto → standard…)
            elif not self.message.isVisible():
                c = self.chaines[self.index]
                self.montrer_message(f"{c['numero']}  {c['nom']}\nchaîne indisponible")
        for p in self.pips:
            if p.lecteur.get_state() not in (vlc.State.Error, vlc.State.Ended):
                continue
            if p.flux_restants and time.monotonic() - p.debut_flux < ESSAI_FLUX:
                self.lancer_flux_pip(p)  # flux refusé : qualité suivante, comme pour la grande image
            elif not p.indisponible:
                p.indisponible = True
                p.fenetre.update()
        if self.enregistreur is not None:
            if self.enregistreur.get_state() in (vlc.State.Error, vlc.State.Ended):
                if self.flux_enr_restants and time.monotonic() - self.debut_flux_enr < ESSAI_FLUX:
                    refusee = self.qualite_enr
                    self.lancer_enregistreur()
                    c = self.chaine_enr
                    self.afficher(f"● Enregistrement : {c['numero']} {c['nom']} ({self.qualite_enr} : "
                                  f"la Freebox refuse le flux {refusee})", 4000)
                else:
                    self.arreter_enregistrement(interrompu=True)
            else:
                texte = duree_lisible(time.monotonic() - self.debut_enr)
                if texte != self.duree_enr.text():
                    self.duree_enr.setText(texte)
                self.maj_bande()

    # --- clavier --------------------------------------------------------------
    def touche(self, e):
        k, texte = e.key(), e.text()
        if k == Qt.Key_P:
            self.basculer_epingle()
        elif k == Qt.Key_L:
            self.basculer_liste()
        elif k in (Qt.Key_Up, Qt.Key_PageUp):
            self.jouer(self.index + 1)
        elif k in (Qt.Key_Down, Qt.Key_PageDown):
            self.jouer(self.index - 1)
        elif k == Qt.Key_M:
            self.couper_son()
        elif k == Qt.Key_Plus:
            self.changer_volume(5)
        elif k == Qt.Key_Minus:
            self.changer_volume(-5)
        elif k == Qt.Key_F:
            self.basculer_plein_ecran()
        elif k == Qt.Key_R:
            self.basculer_enregistrement()
        elif k == Qt.Key_Escape:
            if self.menu_pip_ouvert():
                self.fermer_volet_pip()
            elif self.aide_ouverte():
                self.basculer_aide()
            elif self.plein:
                self.basculer_plein_ecran()
            else:
                self.cacher_liste()
        elif texte and texte.isdigit():
            self.saisie = (self.saisie + texte)[-4:]
            self.afficher(f"Chaîne {self.saisie}_", 1500)
            self.plus_tard("saisie", 1300, self.valider_saisie)
        elif k in (Qt.Key_Return, Qt.Key_Enter) and self.saisie:
            self.valider_saisie()

    def valider_saisie(self):
        numero, self.saisie = self.saisie, ""
        if not numero:
            return
        for i, c in enumerate(self.chaines):
            if c["numero"] == int(numero):
                self.jouer(i)
                return
        self.afficher(f"Pas de chaîne {int(numero)}")

    # --- son ------------------------------------------------------------------
    def changer_volume(self, ecart):
        v = max(0, min(150, int(self.reglages["volume"]) + ecart))
        self.reglages["volume"] = v
        if self.lecteur is not None:
            self.lecteur.audio_set_volume(v)
        if self.muet:
            self.couper_son(afficher=False)
        self.afficher(f"🔊 Volume {v}", 1200)
        self.sauver_plus_tard()

    def couper_son(self, afficher=True):
        self.muet = not self.muet
        if self.lecteur is not None:
            self.lecteur.audio_set_mute(self.muet)
        self.peindre_boutons()
        if afficher:
            self.afficher("🔇 Son coupé" if self.muet else f"🔊 Volume {self.reglages['volume']}")

    # --- chaînes --------------------------------------------------------------
    def demarrer(self):
        self.placer_annexes()
        if self.reglages.get("epingle"):
            self.basculer_epingle(afficher=False)
        self.montrer_message("Chargement…")
        self.qapp.processEvents()
        # VLC n'est chargé qu'ici, la fenêtre déjà affichée : elle apparaît tout de suite au lancement.
        # --no-sout-mp4-faststart : à l'arrêt d'un enregistrement, l'index est écrit à la fin du MP4
        # au lieu de recopier tout le fichier (arrêt immédiat même après des heures)
        self.vlc = vlc.Instance(["--no-video-title-show", "--network-caching=1200", "--quiet",
                                 "--no-sout-mp4-faststart"])
        self.lecteur = self.vlc.media_player_new()
        self.lecteur.video_set_mouse_input(False)
        self.lecteur.video_set_key_input(False)
        self.lecteur.set_hwnd(int(self.video.winId()))
        # « v1.0 » en tout petit et transparent dans le coin bas droit de l'image (demande du 19/11/2026)
        self.lecteur.video_set_marquee_string(vlc.VideoMarqueeOption.Text, VERSION.split()[-1])
        self.lecteur.video_set_marquee_int(vlc.VideoMarqueeOption.Position, 8 + 2)  # 8 = bas, 2 = droite
        self.lecteur.video_set_marquee_int(vlc.VideoMarqueeOption.Color, 0xFFFFFF)
        self.lecteur.video_set_marquee_int(vlc.VideoMarqueeOption.Opacity, 90)  # sur 255 : peu visible
        self.chaines = charger_chaines()
        if not self.chaines:
            self.montrer_message("Freebox injoignable : la liste des chaînes n'a pas pu être lue.\n"
                                 "Le PC doit être sur le réseau de la Freebox.")
            return
        voulue = self.reglages.get("chaine")
        index = next((i for i, c in enumerate(self.chaines) if c["numero"] == voulue), 0)
        self.jouer(index)

    def ordre_des_flux(self, chaine):
        """Qualités à essayer pour l'image : la qualité choisie (auto par défaut), puis les autres."""
        voulue = self.reglages.get("qualite", "auto")
        ordre = [voulue] + QUALITES + list(chaine["flux"])
        return [q for q in dict.fromkeys(ordre) if q in chaine["flux"]]

    def texte_en_cours(self):
        c = self.chaines[self.index]
        return f"▶  {c['numero']}  {c['nom']}  ·  {self.qualite_en_cours}"

    def jouer(self, index):
        if not self.chaines:
            return
        self.index = index % len(self.chaines)
        c = self.chaines[self.index]
        self.montrer_message("")
        self.flux_restants = self.ordre_des_flux(c)
        self.lancer_flux()
        if self.liste_ouverte:  # liste ouverte : le nom s'y lit, rien sur l'image
            self.remplir_liste()
        else:
            self.afficher(f"{c['numero']}  {c['nom']}")
        self.reglages["chaine"] = c["numero"]
        self.sauver_plus_tard()

    def lancer_flux(self):
        c = self.chaines[self.index]
        self.qualite_en_cours = self.flux_restants.pop(0)
        self.adresse_en_cours = c["flux"][self.qualite_en_cours]
        self.lecteur.set_media(self.vlc.media_new(self.adresse_en_cours))
        self.lecteur.play()
        self.debut_flux = time.monotonic()
        self.volume_applique = False
        self.version_posee = False
        self.version_montree = None
        self.tele.setWindowTitle(f"PipTele-multiscreen · {c['numero']} {c['nom']} ({self.qualite_en_cours})")
        if self.panneau is not None:
            self.panneau.en_tete.update()

    def changer_qualite(self, qualite):
        self.reglages["qualite"] = qualite
        self.jouer(self.index)

    def poser_version(self):
        """Écrit « v1.0 » dans l'image. Sa taille se compte en pixels de l'image reçue : une même part de sa
        hauteur, quelle que soit la qualité (HD ou standard). Vrai une fois posé."""
        m = self.lecteur
        try:
            w, h = m.video_get_size(0)
        except vlc.VLCException:
            return False
        if not (w and h):
            return False
        m.video_set_marquee_int(vlc.VideoMarqueeOption.Size, max(8, round(h * 0.024)))
        # VLC aligne le texte à droite sur la largeur reçue, avant l'étirement de l'image à son format
        # (1440×1080 montrée en 1920×1080, 720×576 en 1047×576) : l'écart au bord est compté au-delà
        m.video_set_marquee_int(vlc.VideoMarqueeOption.X, round(h * 0.014) - (self.largeur_etiree(w) - w))
        m.video_set_marquee_int(vlc.VideoMarqueeOption.Y, round(h * 0.010))  # écart au bord bas
        self.version_montree = None  # affiché (ou caché) aussitôt par surveiller_une_fois
        return True

    def largeur_etiree(self, w):
        """Largeur de l'image reçue une fois étirée à son format (pixels non carrés) ; w si inconnue."""
        try:
            for piste in self.lecteur.get_media().tracks_get() or ():
                if piste.type == vlc.TrackType.video:
                    # en C, audio, video et subtitle se partagent la même case : on la lit par la première
                    v = ctypes.cast(piste.audio, ctypes.POINTER(vlc.VideoTrack)).contents
                    if v.width == w and v.sar_num and v.sar_den:
                        return round(w * v.sar_num / v.sar_den)
        except (AttributeError, ValueError, OSError):
            pass
        return w

    # --- PIP : d'autres chaînes en petit dans les coins de l'image -----------
    def basculer_pip(self):
        """Clic sur PIP : son menu (PIP 1, PIP 2, PIP 3), comme au survol."""
        self.montrer_volet_pip()

    def echanger_pip(self, petite=None):
        """La petite chaîne passe en grand (avec le son), la grande en petit (demande du 17/11/2026)."""
        if petite is None:
            petite = self.pip_derniere if self.pip_derniere in self.pips else (self.pips[-1] if self.pips else None)
        if petite is None or petite.index is None:
            return
        grande, ancienne = self.index, petite.index
        self.lancer_pip(grande, petite)
        self.jouer(ancienne)

    def lancer_pip(self, index, petite):
        """Met la chaîne `index` dans la petite image `petite`."""
        petite.index = index % len(self.chaines)
        petite.indisponible = False
        self.pip_derniere = petite
        if petite.fenetre is None:
            petite.fenetre = FenetrePip(self, petite)
        if petite.lecteur is None:
            petite.lecteur = self.vlc.media_player_new()
            petite.lecteur.video_set_mouse_input(False)  # les clics vont à la fenêtre (échanger, déplacer)
            petite.lecteur.video_set_key_input(False)
            petite.lecteur.set_hwnd(int(petite.fenetre.video.winId()))
        petite.flux_restants = self.ordre_des_flux(self.chaines[petite.index])
        self.lancer_flux_pip(petite)
        self.placer_annexes()
        if not self.reduite:
            petite.fenetre.show()
        self.appliquer_dessus()
        petite.fenetre.update()
        petite.fenetre.enr.rafraichir()  # ● ou ■ selon que sa nouvelle chaîne s'enregistre
        if self.liste_ouverte:
            self.remplir_liste()
        self.peindre_boutons()
        self.peindre_volet()

    def lancer_flux_pip(self, petite):
        c = self.chaines[petite.index]
        qualite = petite.flux_restants.pop(0)
        media = self.vlc.media_new(c["flux"][qualite])
        media.add_option(":no-audio")  # le son reste celui de la grande image
        petite.lecteur.set_media(media)
        petite.lecteur.play()
        petite.debut_flux = time.monotonic()

    def fermer_pip(self, petite):
        if petite not in self.pips:
            return
        self.pips.remove(petite)
        lecteur, petite.lecteur = petite.lecteur, None
        if lecteur is not None:
            lecteur.stop()
            lecteur.release()
        if petite.fenetre is not None:
            petite.fenetre.hide()
            petite.fenetre.deleteLater()
            petite.fenetre = None
        if self.pip_derniere is petite:
            self.pip_derniere = self.pips[-1] if self.pips else None
        self.peindre_boutons()
        self.peindre_volet()

    def fermer_les_pip(self):
        for p in list(self.pips):
            self.fermer_pip(p)

    def appui_pip(self, petite):
        pos = QCursor.pos()
        self.depart_pip = (pos.x(), pos.y())
        if not petite.incrustee and not self.plein and petite.fenetre is not None:
            # Aéro : glisser la petite image la fait courir le long des bords de la télé
            self.reprendre_la_main()
            self.action = "pip"
            self.pip_glissee = petite
            g = petite.fenetre.geometry()
            self.decalage_pip = (pos.x() - g.x(), pos.y() - g.y())
            return
        self.appui_rail()  # incrustée : glisser la petite image déplace la télé, comme la languette

    # --- disposition des petites images : incrustée ou Aéro (demande du 02/12/2026) ----------
    def disposition_pip(self):
        d = self.reglages.get("disposition_pip")
        return d if d in DISPOSITIONS_PIP else "incrustee"

    def choisir_disposition(self, disposition):
        self.reglages["disposition_pip"] = disposition
        self.sauver()
        self.placer_annexes()
        self.peindre_volet()
        self.fermer_volet_pip()  # le choix fait, le menu se replie
        self.afficher(f"Petites images : {NOMS_DISPOSITIONS[disposition]}")

    def position_aero(self, bord, part, lp, hp):
        """Coin haut gauche d'une petite image Aéro collée à `bord` (haut, bas, droite) de la télé, à `part`
        de sa longueur (0 : début, 1 : fin) ; None s'il n'y a pas la place sur l'écran de ce côté."""
        x, y, l, h = self.cadre()
        e = self.ecart
        _, zone = ecran_de(hwnd=self.hwnd)
        if bord in ("haut", "bas"):
            qx = x + part * max(0, l - lp)
            if bord == "haut":
                qy = y - e - hp
            else:  # sous la bande de l'enregistrement quand elle est sous la télé
                hb = self.hauteur_bande
                bande = self.enregistreur is not None and y + h + e + hb <= zone.bottom
                qy = y + h + e + (hb + e if bande else 0)
        else:
            qx, qy = x + l + e, y + part * max(0, h - hp)
        if qx < zone.left or qy < zone.top or qx + lp > zone.right or qy + hp > zone.bottom:
            return None
        return round(qx), round(qy)

    def empiler_aero(self, places, bords, parts, lp, hp):
        """Aéro : sur chaque bord, les petites images se rangent sans se chevaucher, à `ecart` l'une de l'autre ;
        trop nombreuses pour la longueur du bord, elles rétrécissent, la télé ne bouge pas (demande du
        02/12/2026 : trois PIP à droite se chevauchaient). Corrige `places` ; rend les tailles de celles placées."""
        x, y, l, h = self.cadre()
        e, t = self.ecart, self.hauteur_titre_pip
        _, zone = ecran_de(hwnd=self.hwnd)
        # seulement la partie de la télé visible sur l'écran (une télé glissée sous la barre des tâches, ou
        # en partie hors de l'écran, ne doit pas y emmener les petites images)
        vy, vh = max(y, zone.top), min(y + h, zone.bottom) - max(y, zone.top)
        vx, vl = max(x, zone.left), min(x + l, zone.right) - max(x, zone.left)
        tailles = {}
        for bord in BORDS_AERO:
            groupe = sorted((p for p in self.pips if places[p] is not None and bords[p] == bord),
                            key=lambda p: (parts[p], p.numero))
            if not groupe:
                continue
            n = len(groupe)
            if bord == "droite":  # le long de la hauteur visible
                hq = max(t + 20, min(hp, (vh - (n - 1) * e) // n))
                lq = lp if hq == hp else round((hq - t) * RAPPORT)
                debut, longueur, taille = vy, vh, hq
            else:  # le long de la largeur visible
                lq = max(60, min(lp, (vl - (n - 1) * e) // n))
                hq = hp if lq == lp else round(lq / RAPPORT) + t
                debut, longueur, taille = vx, vl, lq
            # place voulue, puis écartées sans sortir du bord
            v = [round(debut + parts[p] * max(0, longueur - taille)) for p in groupe]
            for i in range(1, n):
                v[i] = max(v[i], v[i - 1] + taille + e)
            v[-1] = min(v[-1], debut + longueur - taille)
            for i in range(n - 2, -1, -1):
                v[i] = min(v[i], v[i + 1] - taille - e)
            if n >= 3:  # les trois sur un même bord : espaces égaux, du début à la fin du bord
                v = [debut + round(i * (longueur - taille) / (n - 1)) for i in range(n)]
            for p, w in zip(groupe, v):
                if bord == "droite":
                    places[p] = (x + l + e, w)
                elif bord == "haut":
                    places[p] = (w, y - e - hq)
                else:
                    places[p] = (w, places[p][1])
                tailles[p] = (lq, hq)
        return tailles

    def autre_bord(self, bord, part, lp, hp, sans_droite=False):
        """Bord de remplacement d'une petite image Aéro dont le bord n'a pas la place sur l'écran : haut ou bas →
        le bord droit, sinon le bord opposé ; droit → haut ou bas, celui qui a le plus de place. (None, part) si
        aucun bord n'a la place."""
        if bord == "droite":
            return self.bord_libre(lp, hp), 1.0
        oppose = "bas" if bord == "haut" else "haut"
        cote = 1.0 if bord == "bas" else 0.0  # au bord droit, du côté d'où elle vient (puis l'autre bout)
        essais = ([] if sans_droite else [("droite", cote), ("droite", 1.0 - cote)]) + [(oppose, part)]
        for b, q in essais:
            if self.position_aero(b, q, lp, hp) is not None:
                return b, q
        return None, part

    def bord_libre(self, lp, hp):
        """Bord haut ou bas de la télé où une petite image tient sur l'écran, celui qui a le plus de place ;
        None si aucun (elle repasse alors dans l'image)."""
        x, y, l, h = self.cadre()
        _, zone = ecran_de(hwnd=self.hwnd)
        possibles = [(y - zone.top, "haut"), (zone.bottom - (y + h), "bas")]
        possibles = [(place, b) for place, b in possibles if self.position_aero(b, 1.0, lp, hp) is not None]
        return max(possibles)[1] if possibles else None

    def glisser_pip_aero(self):
        """La petite image suit la souris en restant collée au bord le plus proche (haut, bas ou droite), là
        où l'écran a la place ; sa place est retenue pour les lancements suivants."""
        p = self.pip_glissee
        if p is None or p not in self.pips or p.fenetre is None:
            return
        pos = QCursor.pos()
        lp, hp = p.fenetre.width(), p.fenetre.height()
        cx = pos.x() - self.decalage_pip[0] + lp / 2  # centre voulu de la petite image
        cy = pos.y() - self.decalage_pip[1] + hp / 2
        x, y, l, h = self.cadre()
        e = self.ecart
        meilleur = None
        for bord in BORDS_AERO:
            if bord in ("haut", "bas"):
                part = (cx - lp / 2 - x) / max(1, l - lp)
                ligne = y - e - hp / 2 if bord == "haut" else y + h + e + hp / 2
                ecart = abs(cy - ligne)
            else:
                part = (cy - hp / 2 - y) / max(1, h - hp)
                ecart = abs(cx - (x + l + e + lp / 2))
            part = min(1.0, max(0.0, part))
            if self.position_aero(bord, part, lp, hp) is None:
                continue
            if meilleur is None or ecart < meilleur[0]:
                meilleur = (ecart, bord, part)
        if meilleur is None:
            return
        _, p.bord, p.part = meilleur
        places = dict(self.reglages.get("places_aero") or {})
        places[str(p.numero)] = [p.bord, round(p.part, 4)]
        self.reglages["places_aero"] = places
        self.placer_annexes()

    def relache_pip(self, petite):
        pos = QCursor.pos()
        bouge = abs(pos.x() - self.depart_pip[0]) + abs(pos.y() - self.depart_pip[1]) > 4
        self.relache()
        if self.double_pip:  # second clic d'un double-clic : l'échange est déjà fait, on ne revient pas
            self.double_pip = False
        elif not bouge and petite in self.pips:
            # clic sur une petite image : elle remplace la grande, qui prend sa place (demande du 19/11/2026)
            self.echanger_pip(petite)

    def double_clic_pip(self, petite):
        """Un double-clic compte pour un seul clic : sans cela, le second clic rendrait la chaîne échangée."""
        self.double_pip = True

    def menu_pip(self, petite):
        self.pip_derniere = petite  # le menu « Échanger » vise la petite image cliquée
        self.menu_contextuel()

    def suivre_croix_pip(self, px, py):
        """✕ au bout du bandeau de la petite image sous la souris, pour la fermer (19/11/2026)."""
        for p in self.pips:
            f = p.fenetre
            dessus = (not self.reduite and self.action is None and f.isVisible()
                      and f.geometry().contains(QPoint(px, py)))
            if dessus != f.croix.isVisible():
                f.croix.setVisible(dessus)

    # --- menu du bouton PIP : PIP 1, PIP 2, PIP 3 (demande du 19/11/2026) -----------------
    def pip_numero(self, n):
        return next((p for p in self.pips if p.numero == n), None)

    def chaine_pip_choisie(self, n):
        """Chaîne choisie pour PIP n dans le menu PIP (gardée dans les réglages) ; None tant qu'il est vierge :
        aucune chaîne imposée (demande du 19/11/2026)."""
        choix = self.reglages.get("chaines_pip") or []
        if len(choix) >= n and choix[n - 1] is not None:
            return next((i for i, c in enumerate(self.chaines) if c["numero"] == choix[n - 1]), None)
        return None

    def ouvrir_pip(self, n):
        index = self.chaine_pip_choisie(n)
        if not self.chaines or self.vlc is None or self.pip_numero(n) is not None or index is None:
            return
        if self.plein:  # aucune petite image ne s'ouvre en plein écran (demande du 02/12/2026)
            return
        petite = PetiteImage(COINS_PIP[n - 1])
        place = (self.reglages.get("places_aero") or {}).get(str(n))  # place Aéro retenue
        if isinstance(place, list) and len(place) == 2 and place[0] in BORDS_AERO:
            try:
                petite.bord, petite.part = place[0], min(1.0, max(0.0, float(place[1])))
            except (TypeError, ValueError):
                pass
        self.pips.append(petite)
        self.lancer_pip(index, petite)

    def basculer_un_pip(self, n):
        """Ligne du menu : PIP n fermé s'ouvre sur sa chaîne ; ouvert, il se ferme ; vierge, sa liste des
        chaînes s'ouvre pour lui en choisir une."""
        petite = self.pip_numero(n)
        if petite is None and self.plein:  # plein écran : on ferme une petite image, on n'en ouvre pas
            return
        if petite is None and self.chaine_pip_choisie(n) is None:
            self.choisir_chaine_pip(n)
            return
        if petite is None:
            self.ouvrir_pip(n)
        else:
            self.fermer_pip(petite)
        self.fermer_volet_pip()  # le choix fait, le menu se replie (sa remarque du 19/11/2026)

    def choisir_chaine_pip(self, n):
        """Ouvre le menu PIP avec, à côté, la liste des chaînes de PIP n."""
        if self.plein:
            return
        if not self.menu_pip_ouvert():
            self.montrer_volet_pip()
            self.volet_tenu = True  # ouvert par le clic droit, loin de la souris : il attend qu'elle y vienne
        self.ligne_survolee = n
        self.peindre_volet()
        self.annuler_minuteur("cascade")
        self.montrer_cascade(n)

    def menu_pip_ouvert(self):
        return self.volet_pip is not None and self.volet_pip.isVisible()

    def fermer_volet_pip(self):
        self.annuler_minuteur("cascade")
        clavier_dans_liste = self.cascade_pip is not None and self.cascade_pip.isActiveWindow()
        for w in (self.cascade_pip, self.volet_pip):
            if w is not None:
                w.hide()
        self.ligne_survolee = None
        self.volet_tenu = False
        if clavier_dans_liste:  # le clavier revient à la télé (flèches, M, Échap…)
            self.reprendre_la_main()

    def survoler_ligne_volet(self, n):
        """Survol d'une ligne : elle s'éclaire ; si la souris s'y arrête un instant, la liste des chaînes de ce
        PIP s'ouvre à droite (un simple passage ne l'ouvre pas ; › l'ouvre tout de suite)."""
        if n != self.ligne_survolee:
            self.ligne_survolee = n
            self.peindre_volet()
        if self.cascade_n != n or self.cascade_pip is None or not self.cascade_pip.isVisible():
            self.plus_tard("cascade", 450, lambda: self.montrer_cascade(n))

    def montrer_volet_pip(self):
        """Menu déployé à droite du bouton PIP, son haut aligné sur le haut du bouton ; jamais en plein écran."""
        if not self.chaines or self.reduite or self.plein:
            return
        if self.volet_pip is None:
            self.volet_pip = Volet(self)
            self.appliquer_dessus()
        self.ligne_survolee = None
        self.annuler_minuteur("cascade")
        if self.cascade_pip is not None:
            self.cascade_pip.hide()
        b = self.boutons["pip"]
        haut_gauche = b.mapToGlobal(QPoint(0, 0))
        _, zone = ecran_de(hwnd=self.hwnd)
        hv = self.volet_pip.height()
        y = min(haut_gauche.y(), zone.bottom - hv)
        self.volet_pip.move(haut_gauche.x() + b.width() + self.ecart, y)
        self.volet_pip.update()
        self.volet_pip.show()
        self.volet_pip.raise_()

    def montrer_cascade(self, n):
        v = self.volet_pip
        if v is None or not v.isVisible():
            return
        if self.cascade_pip is None:
            self.cascade_pip = Cascade(self)
            self.appliquer_dessus()
        c = self.cascade_pip
        nouveau = n != self.cascade_n
        self.cascade_n = n
        c.titre.setText(f"PIP {n}  ·  choisir sa chaîne")
        if nouveau and c.entree.text():
            c.entree.setText("")  # remplit la liste
        else:
            self.remplir_cascade()
        s = self.echelle
        _, zone = ecran_de(hwnd=self.hwnd)
        _, ty, _, th = self.cadre()
        # à hauteur de la télé : elle ne pend plus sous l'image (sa remarque du 19/11/2026)
        lc = round(260 * s)
        hc = max(v.height(), min(round(300 * s), th))
        g = v.geometry()
        x = g.right() + 1 + self.ecart
        if x + lc > zone.right:
            x = g.left() - lc - self.ecart
        y = min(g.top(), ty + th - hc)
        y = min(max(zone.top, y), zone.bottom - hc)
        c.setGeometry(x, y, lc, hc)
        c.show()
        c.raise_()

    def chaine_pip_actuelle(self, n):
        petite = self.pip_numero(n)
        return petite.index if petite is not None else self.chaine_pip_choisie(n)

    def remplir_cascade(self):
        c = self.cascade_pip
        if c is None or self.cascade_n is None or not self.chaines:
            return
        mot = c.entree.text().strip().lower()
        self.visibles_cascade = [i for i, ch in enumerate(self.chaines)
                                 if not mot or mot in ch["nom"].lower() or mot == str(ch["numero"])]
        c.liste.remplir([(i, self.chaines[i]["numero"], self.chaines[i]["nom"]) for i in self.visibles_cascade])
        actuelle = self.chaine_pip_actuelle(self.cascade_n)
        if actuelle in self.visibles_cascade:
            c.liste.choisir(self.visibles_cascade.index(actuelle))

    def deplacer_cascade(self, pas):
        c = self.cascade_pip
        if c is None or not self.visibles_cascade:
            return
        actuelle = c.liste.rangee_choisie()
        rangee = max(0, min(len(self.visibles_cascade) - 1, (actuelle + pas) if actuelle is not None else 0))
        c.liste.choisir(rangee, centrer=False)

    def choisir_cascade(self, premiere=False):
        c = self.cascade_pip
        rangee = c.liste.rangee_choisie()
        if rangee is None:
            if not (premiere and self.visibles_cascade):
                return
            rangee = 0
        self.definir_chaine_pip(self.cascade_n, self.visibles_cascade[rangee])

    def definir_chaine_pip(self, n, index):
        """La chaîne choisie passe aussitôt dans PIP n (ouvert s'il était fermé) et devient sa chaîne,
        gardée dans les réglages pour les lancements suivants."""
        choix = list(self.reglages.get("chaines_pip") or [])
        choix += [None] * (len(COINS_PIP) - len(choix))
        choix[n - 1] = self.chaines[index]["numero"]
        self.reglages["chaines_pip"] = choix
        self.sauver()
        petite = self.pip_numero(n)
        if petite is None:
            self.ouvrir_pip(n)
        else:
            self.lancer_pip(index, petite)
        self.peindre_volet()
        self.fermer_volet_pip()  # la chaîne choisie, le menu se replie

    def peindre_volet(self):
        if self.volet_pip is not None:
            self.volet_pip.update()

    @staticmethod
    def pont(a, b):
        """Rectangle entre deux cartes posées côte à côte : la souris y passe sans refermer le menu."""
        ga, gb = a.geometry(), b.geometry()
        gauche, droite = (ga, gb) if ga.left() <= gb.left() else (gb, ga)
        haut, bas = max(ga.top(), gb.top()), min(ga.bottom(), gb.bottom())
        if bas <= haut:
            return QRect()
        return QRect(QPoint(gauche.right(), haut), QPoint(droite.left(), bas))

    def suivre_volet_pip(self, px, py):
        """Le menu se replie dès que la souris n'est plus ni sur le bouton PIP, ni sur lui, ni sur la liste
        des chaînes qu'il a ouverte (ni entre deux d'entre eux)."""
        v = self.volet_pip
        if v is None or not v.isVisible():
            return
        c = self.cascade_pip
        b = self.boutons["pip"]
        zone_bouton = QRect(b.mapToGlobal(QPoint(0, 0)), b.size())
        zones = [(zone_bouton, None), (v.geometry(), None), (self.pont(b, v), None)]
        if c is not None and c.isVisible():
            zones += [(c.geometry(), c), (self.pont(v, c), None)]
        point = QPoint(px, py)
        for zone, w in zones:
            if zone.adjusted(-2, -2, 2, 2).contains(point):
                self.volet_tenu = False  # la souris y est venue : il se replie quand elle repart
                if w is c and c is not None and self.ligne_survolee != self.cascade_n:  # sa ligne reste éclairée
                    self.ligne_survolee = self.cascade_n
                    self.peindre_volet()
                return
        if not self.volet_tenu:
            self.fermer_volet_pip()

    # --- aide du bouton « ? » (demande du 19/11/2026) ---------------------------------
    def aide_ouverte(self):
        return self.fenetre_aide is not None and self.fenetre_aide.isVisible()

    def basculer_aide(self):
        if self.aide_ouverte():
            self.fenetre_aide.hide()
        else:
            if self.fenetre_aide is None:
                self.fenetre_aide = FenetreAide(self)
                self.appliquer_dessus()
            self.placer_aide()
            self.fenetre_aide.show()
            self.fenetre_aide.raise_()
            self.fenetre_aide.texte.verticalScrollBar().setValue(0)
        self.peindre_boutons()

    def placer_aide(self):
        """À droite de la télé, et de ce qui y est collé (petites images Aéro, liste), sur toute sa hauteur
        (demande du 02/12/2026) ; à gauche de la languette si l'écran manque de place à droite."""
        x, y, l, h = self.cadre()
        _, zone = ecran_de(hwnd=self.hwnd)
        s, e, r = self.echelle, self.ecart, self.largeur_rail
        la = min(round(500 * s), zone.right - zone.left)
        liste = self.panneau.geometry() if self.liste_ouverte and self.panneau is not None else None
        droite = x + l
        for p in self.pips:
            if not p.incrustee and p.bord == "droite" and p.fenetre is not None:
                droite = max(droite, p.fenetre.geometry().right() + 1)
        if liste is not None and self.cote_liste == "droite":
            droite = max(droite, liste.right() + 1)
        ax = droite + e
        if ax + la > zone.right:
            gauche = x - r
            if liste is not None and self.cote_liste == "gauche":
                gauche = min(gauche, liste.left())
            ax = gauche - e - la
            if ax < zone.left:  # ni à droite ni à gauche : contre le bord droit de l'écran
                ax = zone.right - la
        self.fenetre_aide.setGeometry(ax, y, la, h)

    def zoom_aide(self):
        try:
            z = float(self.reglages.get("zoom_aide", 1.0))
        except (TypeError, ValueError):
            z = 1.0
        return min(ZOOM_AIDE[1], max(ZOOM_AIDE[0], z))

    def zoomer_aide(self, pas):
        """Taille du texte des notes : +1 plus grand, −1 plus petit, 0 taille normale ; retenue."""
        z = 1.0 if pas == 0 else round(self.zoom_aide() + 0.1 * pas, 1)
        z = min(ZOOM_AIDE[1], max(ZOOM_AIDE[0], z))
        if z == self.zoom_aide() and pas != 0:
            return
        self.reglages["zoom_aide"] = z
        self.sauver_plus_tard()
        if self.fenetre_aide is not None:
            self.fenetre_aide.remplir()

    # --- enregistrement : un second lecteur copie le flux dans un MP4 --------
    def basculer_enregistrement(self):
        if self.enregistreur is not None:
            self.arreter_enregistrement()
        else:
            self.demarrer_enregistrement()

    def demarrer_enregistrement(self, index=None):
        """Enregistre la chaîne regardée ; avec `index` (● de la liste), cette chaîne-là."""
        if not self.chaines:
            return
        c = self.chaines[self.index if index is None else index]
        os.makedirs(DOSSIER_VIDEOS, exist_ok=True)
        nom = re.sub(r'[\\/:*?"<>|]', "-", f"PipTele-multiscreen {time.strftime('%Y-%m-%d %Hh%M')} - {c['numero']} {c['nom']}")
        self.fichier_enr = os.path.join(DOSSIER_VIDEOS, nom + ".mp4")
        try:  # la protection des dossiers de Windows peut interdire d'écrire dans Vidéos
            with open(self.fichier_enr, "wb"):
                pass
            os.remove(self.fichier_enr)
        except OSError:
            # renvoie à la marche à suivre de l'aide (demande du 02/12/2026 : que le débutant ne panique pas)
            self.afficher("Windows bloque l'enregistrement dans Vidéos.\nPas d'inquiétude : la marche à suivre "
                          "est dans « ? ».", 10000)
            return
        # toujours la HD pour l'enregistrement, quelle que soit la qualité regardée ; si la Freebox
        # refuse la HD (CNews), on prend le meilleur flux suivant
        self.chaine_enr = c
        self.flux_enr_restants = list(dict.fromkeys(q for q in QUALITES_ENREGISTREMENT + list(c["flux"])
                                                    if q in c["flux"]))
        self.lancer_enregistreur()
        self.debut_enr = time.monotonic()
        self.duree_enr.setText("00:00")
        self.maj_bande()
        self.placer_annexes()
        if not self.reduite:
            self.bande.show()
        self.appliquer_dessus()
        self.disposer_rail(self.rail.height())  # place le compteur sous ■
        self.peindre_boutons()
        self.pulser()
        self.remplir_colonne_enr()
        self.afficher(f"● Enregistrement : {c['numero']} {c['nom']} ({self.qualite_enr})")

    def lancer_enregistreur(self):
        if self.enregistreur is not None:  # flux précédent refusé : on le libère
            self.enregistreur.stop()
            self.enregistreur.release()
        c = self.chaine_enr
        self.qualite_enr = self.flux_enr_restants.pop(0)
        destination = self.fichier_enr.replace("\\", "/")
        media = self.vlc.media_new(c["flux"][self.qualite_enr])
        # copie du flux sans réencodage ; une piste image + une piste son ; index écrit à la fin (arrêt rapide)
        media.add_option(f':sout=#std{{access=file,mux=mp4,dst="{destination}"}}')
        media.add_option(":no-sout-all")
        self.enregistreur = self.vlc.media_player_new()
        self.enregistreur.set_media(media)
        self.enregistreur.play()
        self.debut_flux_enr = time.monotonic()

    def arreter_enregistrement(self, interrompu=False, afficher=True):
        enregistreur, self.enregistreur = self.enregistreur, None
        if enregistreur is None:
            return
        duree = duree_lisible(time.monotonic() - self.debut_enr)
        try:
            enregistreur.stop()
        finally:
            enregistreur.release()
        self.duree_enr.setText("")
        self.bande.hide()
        self.disposer_rail(self.rail.height())  # ● reprend toute sa case
        self.peindre_boutons()
        self.remplir_colonne_enr()
        chemin = self.fichier_enr
        taille = os.path.getsize(chemin) if os.path.exists(chemin) else 0
        if taille < 50_000:  # rien d'utile n'a été écrit : on ne laisse pas un fichier vide
            try:
                os.remove(chemin)
            except OSError:
                pass
            message = "Rien n'a été enregistré (flux de la Freebox non reçu)"
        else:
            message = f"{'Enregistrement interrompu' if interrompu else 'Enregistré'} ({duree}) : dossier Vidéos"
        if afficher:
            self.afficher(message, 4000)

    # --- liste des chaînes, à côté de la télé ---------------------
    def basculer_liste(self):
        if self.liste_ouverte:
            self.cacher_liste()
        else:
            self.ouvrir_liste()

    def ouvrir_liste(self):
        if not self.chaines:
            return
        if self.panneau is None:
            self.panneau = Panneau(self)
            self.appliquer_dessus()
        self.filtre_liste = ""
        self.panneau.en_tete.update()
        self.remplir_liste()
        self.liste_ouverte = True
        self.placer_annexes()
        self.panneau.show()
        self.panneau.raise_()
        self.panneau.activateWindow()
        self.panneau.setFocus()
        self.peindre_boutons()

    def changer_filtre(self, texte):
        """Recherche tapée dans la liste : la liste se trie, l'en-tête montre le texte."""
        self.filtre_liste = texte
        self.remplir_liste()
        self.panneau.en_tete.update()

    def cacher_liste(self):
        if self.panneau is None or not self.liste_ouverte:
            return
        self.liste_ouverte = False
        self.panneau.hide()
        # la liste partie, les petites images Aéro reviennent au bord droit et les notes se recollent à la télé
        self.placer_annexes()
        self.peindre_boutons()

    def remplir_liste(self):
        if self.panneau is None:
            return
        mot = self.filtre_liste.strip().lower()
        self.visibles = [i for i, c in enumerate(self.chaines)
                         if not mot or mot in c["nom"].lower() or mot == str(c["numero"])]
        L = self.panneau.liste
        L.remplir([(i, self.chaines[i]["numero"], self.chaines[i]["nom"]) for i in self.visibles])
        if self.index in self.visibles:
            L.choisir(self.visibles.index(self.index))

    def remplir_colonne_enr(self):
        """● en face de chaque chaîne ; ■ rouge vif en face de celle qui s'enregistre (liste et petites images)."""
        if self.panneau is not None:
            self.panneau.liste.viewport().update()
        for p in self.pips:
            if p.fenetre is not None:
                p.fenetre.enr.rafraichir()

    def enregistrer_chaine(self, index):
        """● de la liste : enregistre cette chaîne, même hors de l'écran ; ■ arrête (demande du 19/11/2026).
        Un seul enregistrement à la fois : celui en cours s'arrête avant que le nouveau commence."""
        c = self.chaines[index]
        if self.enregistreur is not None:
            meme = self.chaine_enr is c
            self.arreter_enregistrement(afficher=meme)
            if meme:
                return
        self.demarrer_enregistrement(index)

    def deplacer_selection(self, pas):
        if not self.visibles:
            return
        L = self.panneau.liste
        actuelle = L.rangee_choisie()
        rangee = max(0, min(len(self.visibles) - 1, (actuelle + pas) if actuelle is not None else 0))
        L.choisir(rangee, centrer=False)

    def choisir_dans_liste(self, premiere=False):
        rangee = self.panneau.liste.rangee_choisie()
        if rangee is None:
            if not (premiere and self.visibles):
                return
            rangee = 0
        self.jouer(self.visibles[rangee])  # la liste reste ouverte pour zapper

    # --- menu -----------------------------------------------------------------
    def menu_contextuel(self):
        self.reprendre_la_main()
        m = MenuStudio(self)
        actions = []  # (action, fonction)

        def ajouter(menu, texte, fonction, raccourci=None, cochee=None):
            a = QAction(texte + (f"\t{raccourci}" if raccourci else ""), menu)
            if cochee is not None:
                a.setCheckable(True)
                a.setChecked(cochee)
            menu.addAction(a)
            actions.append((a, fonction))
            return a

        ajouter(m, "Libérer" if self.epingle else "📌 Épingler", self.basculer_epingle, "P")
        ajouter(m, "Fermer la liste" if self.liste_ouverte else "Chaînes…", self.basculer_liste, "L")
        ajouter(m, "Chaîne suivante", lambda: self.jouer(self.index + 1), "↑")
        ajouter(m, "Chaîne précédente", lambda: self.jouer(self.index - 1), "↓")
        qualite = MenuStudio(self, "Qualité", m)
        groupe = QActionGroup(qualite)
        for q in QUALITES:
            a = ajouter(qualite, q, lambda q=q: self.changer_qualite(q), cochee=q == self.reglages.get("qualite",
                                                                                                    "auto"))
            groupe.addAction(a)
        m.addMenu(qualite)
        m.addSeparator()
        ajouter(m, "Quitter le plein écran" if self.plein else "Plein écran", self.basculer_plein_ecran,
                "double-clic")
        ajouter(m, "Remettre le son" if self.muet else "Couper le son", self.couper_son, "M")
        ajouter(m, "■ Arrêter l'enregistrement" if self.enregistreur else "● Enregistrer",
                self.basculer_enregistrement, "R")
        petites = MenuStudio(self, "Petites images (PIP)", m)  # PIP 1, 2, 3 : cochée = ouverte
        for n in range(1, len(COINS_PIP) + 1):
            if self.plein:  # plein écran : seulement fermer, une à une, celles déjà ouvertes (02/12/2026)
                if self.pip_numero(n) is not None:
                    ajouter(petites, f"PIP {n}", lambda n=n: self.basculer_un_pip(n), cochee=True)
            elif self.pip_numero(n) is None and self.chaine_pip_choisie(n) is None:  # vierge : choisir sa chaîne
                ajouter(petites, f"PIP {n}  ·  choisir sa chaîne…", lambda n=n: self.choisir_chaine_pip(n))
            else:
                ajouter(petites, f"PIP {n}", lambda n=n: self.basculer_un_pip(n), cochee=self.pip_numero(n) is not None)
        if not petites.isEmpty():
            m.addMenu(petites)
        if self.pips:
            ajouter(m, "Échanger grande et petite image", self.echanger_pip)
            if not self.plein:
                ajouter(m, "Fermer les petites images", self.fermer_les_pip)
        ajouter(m, "Réduire", self.reduire)
        m.addSeparator()
        ajouter(m, "Fermer", self.quitter)
        choisie = m.exec(QCursor.pos())
        for a, fonction in actions:
            if a is choisie:
                QTimer.singleShot(0, garde(fonction))
                break


def main():
    sys.excepthook = lambda *_: noter_erreur()
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass
    app = QApplication(sys.argv)
    app.setApplicationName("PipTele-multiscreen")
    app.setQuitOnLastWindowClosed(False)  # réduite près de l'horloge, PipTele-multiscreen continue
    rv = RVTV()  # noqa: F841 (gardée en vie jusqu'à la fin)
    app.exec()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        noter_erreur()
        raise
