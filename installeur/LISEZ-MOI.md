# Construire l'installeur de PipTele-multiscreen

L'installeur est un script [Inno Setup 6](https://jrsoftware.org/isinfo.php) : `PipTele-multiscreen.iss`.

Il emballe le contenu du dossier `fichiers`. Ce dépôt n'en contient que les petits fichiers (icône et
licences) ; les autres sont à ajouter avant de compiler :

- `fichiers/RV.TV.pyw` : copie de `PipTele-multiscreen.pyw` (le programme garde ce nom une fois installé).
- `fichiers/python/` : Python 3.15 64 bits « embeddable » (version zip de python.org).
- `fichiers/lib/` : `PySide6` et `shiboken6` réduits à QtCore, QtGui et QtWidgets, et `vlc.py`
  (python-vlc 3.0.21203).
- `fichiers/vlc/` : VLC 3.0.21 64 bits, version zip de videolan.org (`libvlc.dll`, `libvlccore.dll`,
  `plugins`, `COPYING.txt`, `COPYING.LIB.txt`).

Compilation :

```
"%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" PipTele-multiscreen.iss
```

Variante d'essai, sans raccourcis ni lancement : ajouter `/DESSAI`.

Le résultat, `PipTele-multiscreen-v1.0-installation.exe`, s'installe dans le profil de l'utilisateur, sans droits
d'administrateur.
