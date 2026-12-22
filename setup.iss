[Setup]
AppName=Almacén Inmaculada
AppVersion=3.0
DefaultDirName={autopf}\Almacen Inmaculada
DefaultGroupName=Almacén Inmaculada
OutputDir=Instalador
OutputBaseFilename=Instalador_Almacen_Inmaculada_V3
SetupIconFile=ui\assets\ciudad_imagen.ico
Compression=lzma
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64

[Files]
Source: "dist\main\main.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist\main\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Almacén Inmaculada"; Filename: "{app}\main.exe"; IconFilename: "{app}\main.exe"
Name: "{autodesktop}\Almacén Inmaculada"; Filename: "{app}\main.exe"; IconFilename: "{app}\main.exe"

[Run]
Filename: "{app}\main.exe"; Description: "Abrir Almacén Inmaculada ahora"; Flags: nowait postinstall skipifsilent
