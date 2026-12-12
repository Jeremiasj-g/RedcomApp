#define AppVersion "1.0.0"
[Setup]
AppId=RedcomApp.Desktop
AppName=RedcomApp
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\RedcomApp
DefaultGroupName=RedcomApp
PrivilegesRequired=lowest
OutputDir=..\release
OutputBaseFilename=RedcomApp-Setup
SetupIconFile=..\assets\LogoRedcom.ico
UninstallDisplayIcon={app}\RedcomApp.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
[Tasks]
Name: "desktopicon"; Description: "Crear acceso directo en el escritorio"; Flags: unchecked
[Files]
Source: "..\dist\RedcomApp\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\RedcomApp"; Filename: "{app}\RedcomApp.exe"
Name: "{autodesktop}\RedcomApp"; Filename: "{app}\RedcomApp.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\RedcomApp.exe"; Description: "Abrir RedcomApp"; Flags: nowait postinstall skipifsilent
