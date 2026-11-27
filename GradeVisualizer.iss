#define AppName "Grade Visualizer"
#define AppVersion "1.0.0"

[Setup]
AppId={{1B6DD65C-2BB7-4F48-A274-014D63A450B9}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\{#AppName}
DefaultGroupName={#AppName}
UninstallDisplayIcon={app}\GradeVisualizer.exe
OutputDir=installer
OutputBaseFilename=GradeVisualizer-Setup-{#AppVersion}
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
WizardStyle=modern
Compression=lzma2
SolidCompression=yes

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
Source: "dist\GradeVisualizer\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\GradeVisualizer.exe"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\GradeVisualizer.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\GradeVisualizer.exe"; Description: "Launch {#AppName}"; Flags: postinstall nowait skipifsilent
