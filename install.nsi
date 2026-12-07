; Windict Installer Script for Windows XP with Add/Remove Programs Registration
Name "Windict"
OutFile "Windict-Instali.exe"
InstallDir "$PROGRAMFILES\Windict"

RequestExecutionLevel admin

Page directory
Page instfiles

Section "CoreFiles"
  SetOutPath "$INSTDIR"
  
  ; Recursively bundle everything inside dist\main\
  File /r "dist\main\*.*"
  
  ; Create Start Menu shortcut
  CreateDirectory "$SMPROGRAMS\Windict"
  CreateShortCut "$SMPROGRAMS\Windict\Windict.lnk" "$INSTDIR\main.exe" "" "$INSTDIR\bildo.ico" 0
  
  ; Create Uninstaller
  WriteUninstaller "$INSTDIR\uninstall.exe"
  
  ; Register in Windows XP Add or Remove Programs
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Windict" "DisplayName" "Windict"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Windict" "UninstallString" "$INSTDIR\uninstall.exe"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Windict" "DisplayIcon" "$INSTDIR\bildo.ico"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Windict" "Publisher" "Santiago Rojas"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Windict" "DisplayVersion" "1.0.0.0"
  WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Windict" "NoModify" 1
  WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Windict" "NoRepair" 1
  *Verification:* After running the compiled setup on Windows XP, open **Control Panel > Add or Remove Programs** and confirm "Windict" appears in the installed software list with its custom icon.
SectionEnd

Section "Uninstall"
  ; Remove shortcuts
  Delete "$SMPROGRAMS\Windict\Windict.lnk"
  RMDir "$SMPROGRAMS\Windict"
  
  ; Remove Add or Remove Programs registry entry
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Windict"
  
  ; Remove the installation directory
  RMDir /r "$INSTDIR"
  *Verification:* After running the uninstaller, check Add or Remove Programs to confirm "Windict" is completely removed from the list.
SectionEnd