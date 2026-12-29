!cd "..\.."
Unicode True
Name "Douya Frequency Log"
OutFile "build\installer\DouyaFreqLog-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\DouyaFreqLog"
RequestExecutionLevel user
ShowInstDetails show
ShowUnInstDetails show

Page directory
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles

Section "安装豆芽守听日志"
  SetOutPath "$INSTDIR"
  File "build\dist\DouyaFreqLog.exe"
  CreateDirectory "$SMPROGRAMS\Douya Frequency Log"
  CreateShortcut "$SMPROGRAMS\Douya Frequency Log\Douya Frequency Log.lnk" "$INSTDIR\DouyaFreqLog.exe"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\DouyaFreqLog" "DisplayName" "Douya Frequency Log"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\DouyaFreqLog" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\DouyaFreqLog" "InstallLocation" "$INSTDIR"
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\DouyaFreqLog" "NoModify" 1
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\DouyaFreqLog" "NoRepair" 1
SectionEnd

Section "Uninstall"
  Delete "$SMPROGRAMS\Douya Frequency Log\Douya Frequency Log.lnk"
  RMDir "$SMPROGRAMS\Douya Frequency Log"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\DouyaFreqLog"
  RMDir /r "$INSTDIR"
SectionEnd
