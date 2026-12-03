; PipTele-multiscreen — Copyright (C) 2026 Hervé Magnien <herve.magnien@gmail.com>
; Logiciel libre sous licence GNU GPL 3 ou ultérieure (fichiers\LICENSE.txt) ; code source :
; https://github.com/RVMAG/PipTele-multiscreen . Composants et leurs licences : fichiers\Licences des composants.txt.
; Nom de l'application : PipTele-multiscreen depuis le 03/12/2026 (auparavant PipTv-for-Free, et Rv.TV). Les fichiers
; installés gardent leurs noms (RV.TV.pyw, RV.TV.ico) ; même AppId, donc installé par-dessus l'ancien Rv.TV, dont
; les raccourcis sont retirés ([InstallDelete]). Ancien script : anciens\Rv.TV_v1.5_avant_nom_PipTv-for-Free.iss.
; Installeur de Rv.TV v1.5 (19/11/2026, style « Studio télé ») — à compiler avec Inno Setup 6 :
;   "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" Rv.TV.iss
; Contenu (dossier « fichiers ») : RV.TV.pyw (copie de RVTV_qt.pyw, affichage en Qt), son icône,
; python-vlc et PySide6 réduit à QtCore, QtGui et QtWidgets (lib), VLC 3.0.21 portable (vlc)
; et un Python 3.15 réduit (python), pour que l'ami n'ait rien d'autre à installer.
; v0.1 du 17/11/2026 (tkinter) : anciens\Rv.TV_v0.1.iss et anciens\RV.TV_v0.1.pyw. Même AppId :
; v1.5 s'installe par-dessus v0.1.
; Installation dans le profil de l'utilisateur : pas de droits administrateur, et RV.TV peut écrire
; ses réglages à côté de lui. Il lui faut une Freebox avec la télé (liste des chaînes lue sur la box).
; /DESSAI : variante d'essai sans raccourcis ni lancement, pour vérifier l'installation sans toucher
; aux raccourcis de RV.TV déjà présents sur ce PC.

#define Nom "PipTele-multiscreen"
; version renommée 1.0 le 02/12/2026 (était 1.5)
#define Version "1.0"
; auteur, contact et adresses, selon l'usage (demande du 02/12/2026)
#define Auteur "Hervé Magnien"
#define Contact "herve.magnien@gmail.com"
#define Depot "https://github.com/RVMAG/PipTele-multiscreen"

[Setup]
#ifdef ESSAI
AppId={{B02601A3-258A-4350-B40D-93E47031B67D}
AppName={#Nom} (essai)
OutputBaseFilename={#Nom}-v{#Version}-ESSAI
#else
AppId={{8B168D07-FBA7-4469-B511-D3C2D545C94E}
AppName={#Nom}
OutputBaseFilename={#Nom}-v{#Version}-installation
#endif
AppVersion={#Version}
AppVerName={#Nom} v{#Version}
AppPublisher={#Auteur}
AppContact={#Contact}
AppPublisherURL={#Depot}
AppSupportURL={#Depot}/issues
AppUpdatesURL={#Depot}/releases
AppCopyright=Copyright (C) 2026 {#Auteur}
VersionInfoVersion={#Version}
VersionInfoCompany={#Auteur}
VersionInfoCopyright=Copyright (C) 2026 {#Auteur} — GNU GPL 3
VersionInfoDescription={#Nom} — la télévision de la Freebox sur le PC
VersionInfoProductName={#Nom}
VersionInfoProductVersion={#Version}
; page « Accord de licence » : la GNU GPL 3 du programme
LicenseFile=fichiers\LICENSE.txt
DefaultDirName={localappdata}\Programs\{#Nom}
DefaultGroupName={#Nom}
DisableProgramGroupPage=yes
DisableDirPage=auto
PrivilegesRequired=lowest
OutputDir=.
SetupIconFile=fichiers\RV.TV.ico
UninstallDisplayIcon={app}\RV.TV.ico
UninstallDisplayName={#Nom} v{#Version}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
CloseApplications=yes

[Languages]
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "bureau"; Description: "Créer un raccourci sur le Bureau"; GroupDescription: "Raccourcis :"

[Files]
Source: "fichiers\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

#ifndef ESSAI
[InstallDelete]
; raccourcis des anciens noms « Rv.TV » (avant le 02/12/2026) et « PipTv-for-Free » (02/12/2026)
Type: files; Name: "{userprograms}\Rv.TV.lnk"
Type: files; Name: "{userdesktop}\Rv.TV.lnk"
Type: files; Name: "{userprograms}\PipTv-for-Free.lnk"
Type: files; Name: "{userdesktop}\PipTv-for-Free.lnk"

[Icons]
Name: "{userprograms}\{#Nom}"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\RV.TV.pyw"""; WorkingDir: "{app}"; IconFilename: "{app}\RV.TV.ico"; Comment: "La télé de la Freebox"
Name: "{userdesktop}\{#Nom}"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\RV.TV.pyw"""; WorkingDir: "{app}"; IconFilename: "{app}\RV.TV.ico"; Comment: "La télé de la Freebox"; Tasks: bureau

[Run]
Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\RV.TV.pyw"""; WorkingDir: "{app}"; Description: "Lancer {#Nom} maintenant"; Flags: nowait postinstall skipifsilent
#endif

[UninstallDelete]
; fichiers que RV.TV crée en marchant (réglages, liste des chaînes, journal d'erreurs, caches Python)
Type: files; Name: "{app}\reglages.json"
Type: files; Name: "{app}\chaines.json"
Type: files; Name: "{app}\erreurs.txt"
Type: filesandordirs; Name: "{app}\python"
Type: filesandordirs; Name: "{app}\lib"
Type: filesandordirs; Name: "{app}\__pycache__"
Type: dirifempty; Name: "{app}"
