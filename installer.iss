[Setup]
AppName=Kamiguchi Tech Manager
AppVersion=0.3.3
SetupIconFile=assets\app.ico
AppPublisher=Kamiguchi Tech
DefaultDirName={localappdata}\Programs\KamiguchiTechManager
PrivilegesRequired=lowest
OutputBaseFilename=KamiguchiSetup
[Files]
Source: "dist\KamiguchiTechManager\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\Kamiguchi Tech Manager"; Filename: "{app}\KamiguchiTechManager.exe"
