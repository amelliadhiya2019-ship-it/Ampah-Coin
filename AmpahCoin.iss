; Skrip Inno Setup 6 (opsional) - jalankan build_exe.bat dulu, lalu
; buka file ini di Inno Setup Compiler dan tekan F9.
; Hasil: installer_output\Setup_AmpahCoin.exe

[Setup]
AppId={{7C1B7E52-2F3A-4B8E-9D64-A3C5F0E41B27}
AppName=Ampah Coin
AppVersion=1.0.0
AppPublisher=Proyek UAS PBO TI324
; Dipasang per pengguna: tidak perlu hak admin dan database tetap bisa ditulis
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\AmpahCoin
DefaultGroupName=Ampah Coin
DisableProgramGroupPage=yes
OutputDir=installer_output
OutputBaseFilename=Setup_AmpahCoin
SetupIconFile=assets\ampah_coin.ico
UninstallDisplayIcon={app}\AmpahCoin.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "dist\AmpahCoin.exe"; DestDir: "{app}"; Flags: ignoreversion
; Database contoh hanya disalin jika belum ada, dan tidak dihapus saat uninstall
Source: "ampah_coin.db"; DestDir: "{app}"; Flags: onlyifdoesntexist uninsneveruninstall skipifsourcedoesntexist

[Icons]
Name: "{group}\Ampah Coin"; Filename: "{app}\AmpahCoin.exe"
Name: "{autodesktop}\Ampah Coin"; Filename: "{app}\AmpahCoin.exe"

[Run]
Filename: "{app}\AmpahCoin.exe"; Description: "Buka Ampah Coin"; Flags: nowait postinstall skipifsilent
