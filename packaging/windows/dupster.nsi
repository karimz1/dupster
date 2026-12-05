; Dupster installer for Windows (amd64 and arm64), built with NSIS 3 and MUI2.
;
;   makensis /DVERSION=0.2.0 /DVERSION_NUMERIC=0.2.0.0 /DARCH=amd64 ^
;            /DSOURCE=build\gui\installed\Dupster /DOUTFILE=dist\gui\dupster-setup-windows-amd64.exe ^
;            packaging\windows\dupster.nsi
;
; tools/build_gui.py passes these for you. Installs for the current user by
; default (no admin rights needed); "For everyone" installs to Program Files.
; Silent: /S, add /ALLUSERS for everyone. Uninstall silently with Uninstall.exe /S.

; Saved as UTF-8 with a byte order mark, so makensis reads the quotes, German
; and Chinese text correctly.
Unicode true
; Crisp on high-DPI screens: Windows does not stretch the window, and the
; artwork comes in one exact size per display scale (see DpiBranding below).
ManifestDPIAware true
ManifestDPIAwareness "PerMonitorV2,System"
SetCompressor /SOLID lzma

!ifndef VERSION | ARCH | SOURCE | OUTFILE
  !error "Pass /DVERSION, /DARCH, /DSOURCE and /DOUTFILE (see tools/build_gui.py)"
!endif
!ifndef VERSION_NUMERIC
  !define VERSION_NUMERIC "0.0.0.0"
!endif

!define APP "Dupster"
!define PUBLISHER "Karim Zouine"
!define WEBSITE_HOST "dupster.karimzouine.com"
!define URL "https://${WEBSITE_HOST}/"
!define UNINSTALL_KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\Dupster"
!define APP_KEY "Software\Dupster"
!define MENU_KEY "Software\Classes\Directory\shell\Dupster"
!define BG_MENU_KEY "Software\Classes\Directory\Background\shell\Dupster"

!include "MUI2.nsh"
!include "LogicLib.nsh"
!include "FileFunc.nsh"
!include "nsDialogs.nsh"
!include "Sections.nsh"
!include "x64.nsh"

Name "${APP}"
OutFile "${OUTFILE}"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\${APP}"
BrandingText "${APP} ${VERSION} · ${PUBLISHER}"

VIProductVersion "${VERSION_NUMERIC}"
VIAddVersionKey /LANG=0 "ProductName" "${APP}"
VIAddVersionKey /LANG=0 "CompanyName" "${PUBLISHER}"
VIAddVersionKey /LANG=0 "FileDescription" "${APP} Setup"
VIAddVersionKey /LANG=0 "FileVersion" "${VERSION}"
VIAddVersionKey /LANG=0 "ProductVersion" "${VERSION}"
VIAddVersionKey /LANG=0 "LegalCopyright" "© ${PUBLISHER}"

Var AllUsers
Var ScopeMine
Var ScopeAll
Var UpdatePid

; ---------------------------------------------------------------- look
!define MUI_ICON "..\icons\dupster.ico"
!define MUI_UNICON "..\icons\dupster.ico"
!define MUI_HEADERIMAGE
; 100 % artwork; DpiBranding swaps in the set made for the screen's scale.
!define MUI_HEADERIMAGE_BITMAP "branding\header-100.bmp"
!define MUI_HEADERIMAGE_UNBITMAP "branding\header-100.bmp"
!define MUI_WELCOMEFINISHPAGE_BITMAP "branding\wizard-100.bmp"
!define MUI_UNWELCOMEFINISHPAGE_BITMAP "branding\wizard-100.bmp"
!define MUI_CUSTOMFUNCTION_GUIINIT DpiBranding
!define MUI_CUSTOMFUNCTION_UNGUIINIT un.DpiBranding
!define MUI_ABORTWARNING
!define MUI_COMPONENTSPAGE_NODESC
!define MUI_LANGDLL_REGISTRY_ROOT "HKCU"
!define MUI_LANGDLL_REGISTRY_KEY "${APP_KEY}"
!define MUI_LANGDLL_REGISTRY_VALUENAME "InstallerLanguage"
!define MUI_LANGDLL_ALLLANGUAGES

; ---------------------------------------------------------------- pages
!insertmacro MUI_PAGE_WELCOME
Page custom ScopePage ScopePageLeave
!define MUI_PAGE_CUSTOMFUNCTION_PRE SkipForUpdate
!insertmacro MUI_PAGE_COMPONENTS
!define MUI_PAGE_CUSTOMFUNCTION_PRE SkipForUpdate
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\Dupster.exe"
!define MUI_FINISHPAGE_LINK "${WEBSITE_HOST}"
!define MUI_FINISHPAGE_LINK_LOCATION "${URL}"
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "English"
!insertmacro MUI_LANGUAGE "German"
!insertmacro MUI_LANGUAGE "SimpChinese"
!insertmacro MUI_RESERVEFILE_LANGDLL

; ---------------------------------------------------------------- strings
LangString ScopeTitle ${LANG_ENGLISH} "Who should be able to use Dupster?"
LangString ScopeTitle ${LANG_GERMAN} "Wer soll Dupster nutzen können?"
LangString ScopeTitle ${LANG_SIMPCHINESE} "谁可以使用 Dupster？"
LangString ScopeSub ${LANG_ENGLISH} "Install just for you, or for everyone on this PC."
LangString ScopeSub ${LANG_GERMAN} "Nur für dich installieren oder für alle auf diesem PC."
LangString ScopeSub ${LANG_SIMPCHINESE} "只为你安装，或为这台电脑上的所有人安装。"
LangString ScopeMineText ${LANG_ENGLISH} "Just for me (recommended, no admin rights needed)"
LangString ScopeMineText ${LANG_GERMAN} "Nur für mich (empfohlen, keine Administratorrechte nötig)"
LangString ScopeMineText ${LANG_SIMPCHINESE} "仅为我安装（推荐，无需管理员权限）"
LangString ScopeAllText ${LANG_ENGLISH} "For everyone on this PC (may require admin rights)"
LangString ScopeAllText ${LANG_GERMAN} "Für alle auf diesem PC (kann Adminrechte erfordern)"
LangString ScopeAllText ${LANG_SIMPCHINESE} "为这台电脑上的所有人安装（可能需要管理员权限）"
LangString NeedAdmin ${LANG_ENGLISH} "Installing for everyone needs admin rights."
LangString NeedAdmin ${LANG_GERMAN} "Für die Installation für alle sind Administratorrechte nötig."
LangString NeedAdmin ${LANG_SIMPCHINESE} "为所有人安装需要管理员权限。"
LangString WrongArch ${LANG_ENGLISH} "This installer is for ${ARCH} PCs. Please download the matching Dupster installer."
LangString WrongArch ${LANG_GERMAN} "Dieses Installationsprogramm ist für ${ARCH}-PCs. Bitte lade das passende Dupster-Installationsprogramm herunter."
LangString WrongArch ${LANG_SIMPCHINESE} "此安装程序适用于 ${ARCH} 电脑，请下载对应的 Dupster 安装程序。"
LangString UpdateInstallMissing ${LANG_ENGLISH} "The existing Dupster installation could not be found. Open the full installer to install Dupster again."
LangString UpdateInstallMissing ${LANG_GERMAN} "Die vorhandene Dupster-Installation wurde nicht gefunden. Öffne das vollständige Setup, um Dupster erneut zu installieren."
LangString UpdateInstallMissing ${LANG_SIMPCHINESE} "找不到现有的 Dupster 安装。请打开完整安装程序重新安装 Dupster。"
LangString UpdateAppRunning ${LANG_ENGLISH} "Dupster is still running. Close all Dupster windows and try the update again."
LangString UpdateAppRunning ${LANG_GERMAN} "Dupster läuft noch. Schließe alle Dupster-Fenster und versuche das Update erneut."
LangString UpdateAppRunning ${LANG_SIMPCHINESE} "Dupster 仍在运行。请关闭所有 Dupster 窗口后重试更新。"
LangString SecAppName ${LANG_ENGLISH} "Dupster"
LangString SecAppName ${LANG_GERMAN} "Dupster"
LangString SecAppName ${LANG_SIMPCHINESE} "Dupster"
LangString SecMenuName ${LANG_ENGLISH} "Start Menu shortcut"
LangString SecMenuName ${LANG_GERMAN} "Verknüpfung im Startmenü"
LangString SecMenuName ${LANG_SIMPCHINESE} "开始菜单快捷方式"
LangString SecDesktopName ${LANG_ENGLISH} "Desktop shortcut"
LangString SecDesktopName ${LANG_GERMAN} "Verknüpfung auf dem Desktop"
LangString SecDesktopName ${LANG_SIMPCHINESE} "桌面快捷方式"
LangString SecContextName ${LANG_ENGLISH} "“Find duplicates with Dupster” in Explorer’s folder menu"
LangString SecContextName ${LANG_GERMAN} "„Mit Dupster nach Duplikaten suchen“ im Ordnermenü des Explorers"
LangString SecContextName ${LANG_SIMPCHINESE} "在资源管理器的文件夹菜单中添加“使用 Dupster 查找重复文件”"
LangString ContextLabel ${LANG_ENGLISH} "Find duplicates with Dupster"
LangString ContextLabel ${LANG_GERMAN} "Mit Dupster nach Duplikaten suchen"
LangString ContextLabel ${LANG_SIMPCHINESE} "使用 Dupster 查找重复文件"
LangString Description ${LANG_ENGLISH} "Find duplicate files and free up space, safely"
LangString Description ${LANG_GERMAN} "Findet doppelte Dateien und schafft sicher Platz"
LangString Description ${LANG_SIMPCHINESE} "安全地查找重复文件并释放空间"

; ---------------------------------------------------------------- helpers
!macro _IsAdmin _out
  UserInfo::GetAccountType
  Pop ${_out}
!macroend

Function UseAllUsers
  StrCpy $AllUsers 1
  SetShellVarContext all
  StrCpy $INSTDIR "$PROGRAMFILES64\${APP}"
FunctionEnd

Function UseCurrentUser
  StrCpy $AllUsers 0
  SetShellVarContext current
  StrCpy $INSTDIR "$LOCALAPPDATA\Programs\${APP}"
FunctionEnd

; Re-run this installer elevated for an all-users install, then leave.
Function Elevate
  !insertmacro _IsAdmin $0
  ${If} $0 == "Admin"
    Call UseAllUsers
    Return
  ${EndIf}
  ${If} ${Silent}
    SetErrorLevel 740 ; ERROR_ELEVATION_REQUIRED
    Quit
  ${EndIf}
  StrCpy $0 "/ALLUSERS /ELEVATED"
  ${If} $UpdatePid != ""
    StrCpy $0 "$0 /UPDATE=$UpdatePid"
  ${EndIf}
  ExecShell "runas" "$EXEPATH" "$0"
  ${If} ${Errors}
    MessageBox MB_ICONEXCLAMATION "$(NeedAdmin)"
    Abort
  ${EndIf}
  Quit
FunctionEnd

;---------------------------------------------------------------- high DPI
; The window's DPI (Windows 10 1607+), else the system DPI. 96 is 100 %.
!macro DPI_OF_WINDOW OUT
  StrCpy ${OUT} 0
  System::Call 'kernel32::GetModuleHandle(t "user32.dll") p .r8'
  System::Call 'kernel32::GetProcAddress(p r8, m "GetDpiForWindow") p .r9'
  ${If} $9 P<> 0
    System::Call 'user32::GetDpiForWindow(p $HWNDPARENT) i .s'
    Pop ${OUT}
  ${EndIf}
  ${If} ${OUT} < 96
    System::Call 'user32::GetDC(p 0) p .r8'
    System::Call 'gdi32::GetDeviceCaps(p r8, i 88) i .s' ; LOGPIXELSX
    Pop ${OUT}
    System::Call 'user32::ReleaseDC(p 0, p r8)'
  ${EndIf}
!macroend

; Put the artwork for this scale where MUI loads it from, so the welcome and
; finish pages and the header show an exact-size image instead of a stretched
; 100 % one. Picks the smallest set that is at least as large (only ever
; scaled down, by a pixel or two at odd scales).
!macro BRANDING_FOR SCALE UN
  !if "${UN}" == ""
    File "/oname=$PLUGINSDIR\modern-wizard.bmp" "branding\wizard-${SCALE}.bmp"
  !endif
  File "/oname=$PLUGINSDIR\modern-header.bmp" "branding\header-${SCALE}.bmp"
!macroend

!macro DPI_BRANDING_FUNCTION UN
Function ${UN}DpiBranding
  Push $0
  Push $8
  Push $9
  !insertmacro DPI_OF_WINDOW $0
  InitPluginsDir
  ${If} $0 > 216
    !insertmacro BRANDING_FOR 250 "${UN}"
  ${ElseIf} $0 > 168
    !insertmacro BRANDING_FOR 200 "${UN}"
  ${ElseIf} $0 > 144
    !insertmacro BRANDING_FOR 175 "${UN}"
  ${ElseIf} $0 > 120
    !insertmacro BRANDING_FOR 150 "${UN}"
  ${ElseIf} $0 > 96
    !insertmacro BRANDING_FOR 125 "${UN}"
  ${EndIf}
  ${If} $0 > 96
    SetBrandingImage /IMGID=1046 /RESIZETOFIT "$PLUGINSDIR\modern-header.bmp"
  ${EndIf}
  Pop $9
  Pop $8
  Pop $0
FunctionEnd
!macroend
!insertmacro DPI_BRANDING_FUNCTION ""
!insertmacro DPI_BRANDING_FUNCTION "un."

Function .onInit
  SetRegView 64
  ${If} "${ARCH}" == "arm64"
    ${IfNot} ${IsNativeARM64}
      MessageBox MB_ICONSTOP "$(WrongArch)" /SD IDOK
      SetErrorLevel 2
      Quit
    ${EndIf}
  ${ElseIfNot} ${RunningX64}
    MessageBox MB_ICONSTOP "$(WrongArch)" /SD IDOK
    SetErrorLevel 2
    Quit
  ${EndIf}

  Call UseCurrentUser
  ${GetParameters} $R0
  ClearErrors
  ${GetOptions} $R0 "/UPDATE=" $UpdatePid
  ${If} ${Errors}
    StrCpy $UpdatePid ""
  ${Else}
    IntOp $UpdatePid $UpdatePid + 0
  ${EndIf}
  ClearErrors
  ${GetOptions} $R0 "/ALLUSERS" $R1
  ${IfNot} ${Errors}
    Call Elevate
  ${EndIf}
  ${If} $UpdatePid != ""
    ReadRegStr $INSTDIR SHCTX "${APP_KEY}" "InstallDir"
    ${If} $INSTDIR == ""
    ${OrIfNot} ${FileExists} "$INSTDIR\Dupster.exe"
      MessageBox MB_ICONSTOP "$(UpdateInstallMissing)" /SD IDOK
      SetErrorLevel 2
      Quit
    ${EndIf}
    Call KeepExistingComponents
    Goto installer_language
  ${EndIf}
  ; An earlier install decides the default scope and folder.
  ReadRegStr $R2 HKLM "${APP_KEY}" "InstallDir"
  ${If} $R2 != ""
  ${AndIf} $AllUsers == 0
    !insertmacro _IsAdmin $0
    ${If} $0 == "Admin"
      Call UseAllUsers
      StrCpy $INSTDIR $R2
    ${EndIf}
  ${EndIf}
  ReadRegStr $R2 HKCU "${APP_KEY}" "InstallDir"
  ${If} $R2 != ""
  ${AndIf} $AllUsers == 0
    StrCpy $INSTDIR $R2
  ${EndIf}

  installer_language:
  ClearErrors
  ${GetOptions} $R0 "/ELEVATED" $R1
  ${If} ${Errors}
    !insertmacro MUI_LANGDLL_DISPLAY
  ${EndIf}
FunctionEnd

Function SkipForUpdate
  ${If} $UpdatePid != ""
    Abort
  ${EndIf}
FunctionEnd

Function ScopePage
  ${If} $AllUsers == 1
  ${OrIf} $UpdatePid != ""
    Abort
  ${EndIf}
  !insertmacro MUI_HEADER_TEXT "$(ScopeTitle)" "$(ScopeSub)"
  nsDialogs::Create 1018
  Pop $0
  ${NSD_CreateRadioButton} 0 20u 100% 14u "$(ScopeMineText)"
  Pop $ScopeMine
  ${NSD_CreateRadioButton} 0 42u 100% 14u "$(ScopeAllText)"
  Pop $ScopeAll
  ${NSD_Check} $ScopeMine
  nsDialogs::Show
FunctionEnd

Function ScopePageLeave
  ${NSD_GetState} $ScopeAll $0
  ${If} $0 == ${BST_CHECKED}
    Call Elevate
  ${Else}
    Call UseCurrentUser
  ${EndIf}
FunctionEnd

; ---------------------------------------------------------------- install
Section "!$(SecAppName)" SecApp
  SectionIn RO
  ${If} $UpdatePid != ""
    ; Wait for the app to release the exe and its loaded libraries.
    System::Call 'kernel32::OpenProcess(i 0x100000, i 0, i $UpdatePid) p .r0'
    ${If} $0 P<> 0
      System::Call 'kernel32::WaitForSingleObject(p r0, i 30000) i .r1'
      System::Call 'kernel32::CloseHandle(p r0)'
      ${If} $1 != 0
        MessageBox MB_ICONSTOP "$(UpdateAppRunning)" /SD IDOK
        SetErrorLevel 2
        Abort
      ${EndIf}
    ${EndIf}
  ${EndIf}
  SetOutPath "$INSTDIR"
  File /r "${SOURCE}\*.*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"

  WriteRegStr SHCTX "${APP_KEY}" "InstallDir" "$INSTDIR"
  WriteRegStr SHCTX "${APP_KEY}" "Version" "${VERSION}"
  WriteRegStr SHCTX "${UNINSTALL_KEY}" "DisplayName" "${APP}"
  WriteRegStr SHCTX "${UNINSTALL_KEY}" "DisplayIcon" "$\"$INSTDIR\Dupster.exe$\",0"
  WriteRegStr SHCTX "${UNINSTALL_KEY}" "DisplayVersion" "${VERSION}"
  WriteRegStr SHCTX "${UNINSTALL_KEY}" "Publisher" "${PUBLISHER}"
  WriteRegStr SHCTX "${UNINSTALL_KEY}" "Comments" "$(Description)"
  WriteRegStr SHCTX "${UNINSTALL_KEY}" "URLInfoAbout" "${URL}"
  WriteRegStr SHCTX "${UNINSTALL_KEY}" "HelpLink" "${URL}"
  WriteRegStr SHCTX "${UNINSTALL_KEY}" "URLUpdateInfo" "https://${WEBSITE_HOST}/download"
  WriteRegStr SHCTX "${UNINSTALL_KEY}" "InstallLocation" "$INSTDIR"
  ${If} $AllUsers == 1
    WriteRegStr SHCTX "${UNINSTALL_KEY}" "UninstallString" "$\"$INSTDIR\Uninstall.exe$\" /ALLUSERS"
    WriteRegStr SHCTX "${UNINSTALL_KEY}" "QuietUninstallString" "$\"$INSTDIR\Uninstall.exe$\" /ALLUSERS /S"
  ${Else}
    WriteRegStr SHCTX "${UNINSTALL_KEY}" "UninstallString" "$\"$INSTDIR\Uninstall.exe$\""
    WriteRegStr SHCTX "${UNINSTALL_KEY}" "QuietUninstallString" "$\"$INSTDIR\Uninstall.exe$\" /S"
  ${EndIf}
  WriteRegDWORD SHCTX "${UNINSTALL_KEY}" "NoModify" 1
  WriteRegDWORD SHCTX "${UNINSTALL_KEY}" "NoRepair" 1
  ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
  IntFmt $0 "0x%08X" $0
  WriteRegDWORD SHCTX "${UNINSTALL_KEY}" "EstimatedSize" "$0"
SectionEnd

Section "$(SecMenuName)" SecMenu
  CreateShortcut "$SMPROGRAMS\${APP}.lnk" "$INSTDIR\Dupster.exe" "" "$INSTDIR\Dupster.exe" 0 \
    SW_SHOWNORMAL "" "$(Description)"
SectionEnd

Section "$(SecDesktopName)" SecDesktop
  CreateShortcut "$DESKTOP\${APP}.lnk" "$INSTDIR\Dupster.exe" "" "$INSTDIR\Dupster.exe" 0 \
    SW_SHOWNORMAL "" "$(Description)"
SectionEnd

Section "$(SecContextName)" SecContext
  ; Right-click a folder, or the empty space inside one.
  WriteRegStr SHCTX "${MENU_KEY}" "" "$(ContextLabel)"
  WriteRegStr SHCTX "${MENU_KEY}" "Icon" "$\"$INSTDIR\Dupster.exe$\",0"
  WriteRegStr SHCTX "${MENU_KEY}\command" "" "$\"$INSTDIR\Dupster.exe$\" gui $\"%V$\""
  WriteRegStr SHCTX "${BG_MENU_KEY}" "" "$(ContextLabel)"
  WriteRegStr SHCTX "${BG_MENU_KEY}" "Icon" "$\"$INSTDIR\Dupster.exe$\",0"
  WriteRegStr SHCTX "${BG_MENU_KEY}\command" "" "$\"$INSTDIR\Dupster.exe$\" gui $\"%V$\""
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
SectionEnd

Function KeepExistingComponents
  !insertmacro UnselectSection ${SecMenu}
  !insertmacro UnselectSection ${SecDesktop}
  !insertmacro UnselectSection ${SecContext}
FunctionEnd

; ---------------------------------------------------------------- uninstall
Function un.onInit
  SetRegView 64
  SetShellVarContext current
  ${GetParameters} $R0
  ClearErrors
  ${GetOptions} $R0 "/ALLUSERS" $R1
  ${IfNot} ${Errors}
    !insertmacro _IsAdmin $0
    ${If} $0 != "Admin"
      ${If} ${Silent}
        SetErrorLevel 740
        Quit
      ${EndIf}
      ExecShell "runas" "$EXEPATH" "$R0"
      Quit
    ${EndIf}
    SetShellVarContext all
  ${EndIf}
  !insertmacro MUI_UNGETLANGUAGE
FunctionEnd

Section "Uninstall"
  Delete "$SMPROGRAMS\${APP}.lnk"
  Delete "$DESKTOP\${APP}.lnk"
  DeleteRegKey SHCTX "${MENU_KEY}"
  DeleteRegKey SHCTX "${BG_MENU_KEY}"
  DeleteRegKey SHCTX "${UNINSTALL_KEY}"
  DeleteRegKey SHCTX "${APP_KEY}"
  ; Only remove what the installer put there, never the whole folder blindly.
  RMDir /r "$INSTDIR\_internal"
  Delete "$INSTDIR\Dupster.exe"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
SectionEnd
