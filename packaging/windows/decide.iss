; Inno Setup script for the Windows installer. Build the PyInstaller bundle first, then:
;
;   iscc /DAppVersion=2025.3.1 packaging\windows\decide.iss
;
; The installer is written to dist\Decide-<version>-win64-setup.exe

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
; Do not change the AppId, Windows uses it to recognise upgrades of an existing installation.
AppId={{7BF009ED-CFCE-41EC-BC83-DFCA6742D25D}
AppName=Decide Exchange Model
AppVersion={#AppVersion}
AppPublisher=Jelmer Draaijer
AppPublisherURL=https://github.com/foarsitter/decide-exchange-model
DefaultDirName={autopf}\Decide
DisableProgramGroupPage=yes
; Install for the current user only, so no administrator rights are needed.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\..\dist
OutputBaseFilename=Decide-{#AppVersion}-win64-setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\decide-gui.exe

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\..\dist\decide\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\Decide"; Filename: "{app}\decide-gui.exe"
Name: "{autodesktop}\Decide"; Filename: "{app}\decide-gui.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\decide-gui.exe"; Description: "{cm:LaunchProgram,Decide}"; Flags: nowait postinstall skipifsilent
