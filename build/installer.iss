; Inno Setup script — builds dist\PDF2MD-Setup.exe from the PyInstaller onedir
; output at dist\PDF2MD\.
;
; Prereqs (Windows only):
;   1. pyinstaller build\pyinstaller.spec --distpath dist --workpath build\work --noconfirm
;   2. Install Inno Setup: https://jrsoftware.org/isdl.php
;   3. From the repo root:  iscc build\installer.iss
;
; Not code-signed (no Windows cert), so first launch shows a SmartScreen
; "unrecognized app" prompt the user clicks past ("More info" -> "Run anyway").

#define MyAppName "PDF2MD"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "malufloyd"
#define MyAppExeName "PDF2MD.exe"
#define MyAppURL "https://github.com/malufloyd/PDF2MD"

[Setup]
AppId={{9F3B2E4A-1C7D-4E88-9A21-A1B2C3D4E5F6}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
; Paths are relative to this .iss file (build\), hence the ..\ to reach dist\.
OutputDir=..\dist
OutputBaseFilename=PDF2MD-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
; The PyInstaller build is 64-bit; install into Program Files (not x86).
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; Ship the entire onedir folder (exe + _internal + bundled ui/).
Source: "..\dist\PDF2MD\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent
