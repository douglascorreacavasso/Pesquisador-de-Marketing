[Setup]
AppId={{0A93C7E8-FF8E-4B1F-9C79-ABAB9B88D3AD}
AppName=Pesquisador de Marketing
AppVersion=2.4.1
AppPublisher=Douglas Correa Cavasso
DefaultDirName={localappdata}\Programs\PesquisadorMarketing
DefaultGroupName=Pesquisador de Marketing
PrivilegesRequired=lowest
OutputDir=..\dist\instalador
OutputBaseFilename=PesquisadorMarketing-2.4.1-experimental
SetupIconFile=..\identidade_visual\app.ico
UninstallDisplayIcon={app}\PesquisadorMarketing.exe
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Files]
Source: "..\dist\PesquisadorMarketing\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Pesquisador de Marketing"; Filename: "{app}\PesquisadorMarketing.exe"
Name: "{userdesktop}\Pesquisador de Marketing"; Filename: "{app}\PesquisadorMarketing.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; Flags: unchecked
