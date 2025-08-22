; SEE THE DOCUMENTATION FOR DETAILS ON CREATING INNO SETUP SCRIPTS!

#define MyAppName "Sample Timer"
#define MyAppVersion "11.0"
#define MyAppPublisher "H.A ATOLL HOSPITAL"
#define MyAppURL "https://www.yourwebsite.com"
#define MyAppExeName "SampleTimer.exe"

[Setup]
; NOTE: The value of AppId uniquely identifies this application.
AppId={{C4A4E1E1-5B9B-4B9B-8B9B-1A2B3C4D5E6F}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DisableProgramGroupPage=yes
ArchitecturesInstallIn64BitMode=x64
; ADDED: Puts the final setup file in the "Output" folder
OutputDir=Output
OutputBaseFilename=SampleTimer-Setup-v{#MyAppVersion}
Compression=lzma
SolidCompression=yes
WizardStyle=modern
; ADDED: Gives the installer itself your application's icon
SetupIconFile=assets\icon.ico


[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; This single line tells Inno Setup to grab everything PyInstaller created.
Source: "dist\SampleTimerApp\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent