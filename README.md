# PipTv-for-Free

La télévision de la Freebox sur votre PC Windows, dans une fenêtre compacte sans barre de titre, avec jusqu'à
trois autres chaînes en incrustation (PIP) et l'enregistrement d'une chaîne en un clic.

Logiciel libre et gratuit, sous licence GNU GPL 3. Développé par **Hervé Magnien**
(contact : herve.magnien@gmail.com).

![PipTv-for-Free : la télévision et trois incrustations en disposition Aéro, autour de l'image](captures/aero.png)

## Télécharger

Dernière version : **[PipTv-for-Free v1.0](https://github.com/RVMAG/PipTv-for-Free/releases/latest)**,
fichier `PipTv-for-Free-v1.0-installation.exe`.

L'installeur contient tout ce qu'il faut (Python, Qt et VLC) : rien d'autre à installer, et aucun droit
d'administrateur n'est demandé.

**Au premier lancement de l'installeur**, Windows peut afficher « Windows a protégé votre ordinateur », parce
que le programme est nouveau et pas encore connu de Microsoft. Cliquez sur « Informations complémentaires »,
puis sur « Exécuter quand même ».

## Conditions

- Windows 10 ou 11, 64 bits.
- Un abonnement Freebox avec la télévision, et le PC relié au réseau de la Freebox (en Wi-Fi ou par câble) :
  la liste des chaînes est lue sur la box.

## Ce qu'il sait faire

- **Fenêtre compacte** : sans barre de titre, au format 16/9, à déplacer et à agrandir par les quatre coins ;
  épinglable au premier plan ; réductible près de l'horloge, le son continuant.
- **Liste des chaînes** à côté de l'image : tapez un nom ou un numéro pour filtrer, elle reste ouverte pour
  zapper.
- **Incrustations (PIP)** : jusqu'à trois autres chaînes, muettes, chacune avec sa chaîne mémorisée.
  - Disposition **Incrustée** (dans les coins de l'image) ou **Aéro** (hors de l'image, aimantées aux bords
    de la télévision, à glisser le long des bords).
  - Un clic sur une incrustation la passe en grand, avec le son.
- **Enregistrement** en MP4 dans le dossier Vidéos, en HD de préférence, sans réencodage :
  - de la chaîne affichée (bouton ● ou touche R) ;
  - de n'importe quelle chaîne depuis la liste ;
  - de la chaîne d'une incrustation, par la pastille ● de son bandeau.
- **Plein écran** épuré par double-clic.
- **Notes de version et aide** complètes dans le programme (bouton ?), avec un texte agrandissable.

## Captures d'écran

Disposition **Incrustée** : les trois incrustations dans les coins de l'image.

![Disposition Incrustée](captures/incrustee.png)

**Liste des chaînes** ouverte à côté de la télévision.

![Liste des chaînes](captures/liste-des-chaines.png)

**Notes de version et aide** (bouton ?), à droite de la télévision.

![Notes de version](captures/notes-de-version.png)

## Si Windows bloque l'enregistrement

Sur certains PC, la protection « Accès contrôlé aux dossiers » de Windows empêche les programmes inconnus
d'écrire dans le dossier Vidéos. PipTv-for-Free l'indique par un message, et la marche à suivre, pas à pas,
se trouve dans le programme : bouton **?**, rubrique « Si Windows bloque l'enregistrement ».

## Raccourcis clavier

- ↑ ↓ : chaîne suivante ou précédente ; chiffres : accès direct par numéro.
- \+ − ou molette : volume ; M : couper le son.
- L : liste des chaînes ; P : épingler ; R : enregistrer ; F ou double-clic : plein écran ; Échap : revenir.

## Lancer depuis le code source

1. Installez Python 3.15 (64 bits), puis : `pip install PySide6 python-vlc`.
2. Placez VLC 3.0.21 64 bits (version « zip », avec `libvlc.dll`, `libvlccore.dll` et le dossier `plugins`)
   dans un dossier `vlc`, à côté de `PipTv-for-Free.pyw`.
3. Lancez : `pythonw PipTv-for-Free.pyw`.

## Construire l'installeur

Voir [installeur/LISEZ-MOI.md](installeur/LISEZ-MOI.md) (Inno Setup 6).

## Licence

PipTv-for-Free — Copyright (C) 2026 Hervé Magnien.

Ce programme est un logiciel libre : vous pouvez le redistribuer et le modifier selon les termes de la
[GNU GPL version 3](LICENSE) ou (à votre choix) toute version ultérieure. Il est distribué sans aucune
garantie.

Composants livrés dans l'installeur, chacun sous sa propre licence :

- VLC 3.0.21 : LGPL 2.1+ et GPL 2+.
- python-vlc : LGPL 2.1+.
- Qt for Python (PySide6) 6.12 : LGPL 3.
- Python 3.15 : PSF License.

Le détail se trouve dans [installeur/fichiers/Licences des composants.txt](installeur/fichiers/Licences%20des%20composants.txt).

Freebox est une marque de Free. Ce projet est indépendant : il n'est ni affilié à Free ni approuvé par Free.

## Auteur

**Hervé Magnien** — herve.magnien@gmail.com

Remarques et problèmes : [onglet Issues](https://github.com/RVMAG/PipTv-for-Free/issues).
