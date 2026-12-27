; Hooks for the Windows installer (tauri.conf.json: bundle > windows > nsis >
; installerHooks). Tauri's installer script (installer.nsi) inserts these macros.

; Up to version 0.29 the app had another name. Windows knows programs by their
; name, so without this the new version would be a second app next to the old one.
!define OLD_NAME "gnclab"
!define OLD_UNINSTKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\${OLD_NAME}"
Var OldDir               ; install folder of the old app, empty if there is none
Var OldDesktopShortcut   ; 1 if the old app has a shortcut on the desktop

!macro NSIS_HOOK_PREINSTALL
  ReadRegStr $OldDir HKCU "${OLD_UNINSTKEY}" "UninstallString"
  ${If} $OldDir != ""
    ; "C:\...\uninstall.exe", with quotes
    StrCpy $OldDir $OldDir -1 1
    ${GetParent} $OldDir $OldDir
    ; As in every update: ask to close the app if it is open.
    !insertmacro CheckIfAppIsRunning "$OldDir\${OLD_NAME}-desktop.exe" "${PRODUCTNAME}"
  ${EndIf}
!macroend

!macro NSIS_HOOK_POSTINSTALL
  ; The new app is complete: remove the old one. Its uninstaller keeps the
  ; settings (no /DELETEAPPDATA), which the new app takes over at its first
  ; start (src/carry_over.rs). The course folder is not part of the app.
  ${If} $OldDir != ""
    ${If} ${FileExists} "$DESKTOP\${OLD_NAME}.lnk"
      StrCpy $OldDesktopShortcut 1
    ${EndIf}
    ; "_?=" makes ExecWait wait for the end; the uninstaller then cannot delete itself.
    ExecWait '"$OldDir\uninstall.exe" /S _?=$OldDir'
    Delete "$OldDir\uninstall.exe"
    Delete "$OldDir\${OLD_NAME}-desktop.exe"
    ; Files that Python wrote next to the app's files.
    RMDir /r "$OldDir\python"
    RMDir /r "$OldDir\course"
    RMDir "$OldDir"
    Delete "$SMPROGRAMS\${OLD_NAME}.lnk"
    Delete "$DESKTOP\${OLD_NAME}.lnk"
    DeleteRegKey HKCU "${OLD_UNINSTKEY}"
    DeleteRegKey HKCU "Software\github\${OLD_NAME}"
    DeleteRegKey /ifempty HKCU "Software\github"
    ${If} $OldDesktopShortcut = 1
      Call CreateOrUpdateDesktopShortcut
    ${EndIf}
  ${EndIf}

  ; After an update the app's .exe has the same path as before, so Explorer
  ; can keep showing the old icon from its icon cache (Start menu, desktop
  ; shortcut, taskbar). SHCNE_ASSOCCHANGED (0x08000000) tells Explorer to drop
  ; its cached icons and draw them again from the new .exe.
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
!macroend
